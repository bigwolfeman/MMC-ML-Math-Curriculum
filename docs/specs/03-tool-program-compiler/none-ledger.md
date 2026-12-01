# The none ledger

Status: measurement, 2026-11-07, branch `feature/new` at `b9d7fa6` plus eleven waves (W-ADM, W-DSLA, W-DSLB with
its round-2 addendum, W-GFIX58, W-G63, W-VB72, W-VB76, W-GFIX39, W-LIBFIRST, W-VB80, W-OPFIX; one census on the
final tree and one ledger pass for all of them). Worker W-NONE (round 3:
the measured DSL triggers of the Q-DSL audit, the `tool_label` release rule, band 85 retired; integration: §8 round 4).
Rows: [none-ledger.tsv](none-ledger.tsv). Census measurements: [none-ledger.census.json](none-ledger.census.json).
Holdout: `configs/runs/smollm2_dsl_holdout.yaml`. Tool: `scripts/trace_design/none_ledger.py`. Tests:
`tests/curriculum/test_none_ledger.py` (with the staleness gate), `tests/curriculum/test_dsl_holdout.py`. Agent Note:
[DSL holdout](../../../.agents/notes/implemented/architecture/2026-11-06-dsl-holdout.md).

## 1. What this is

A coverage row with status `none` says that a lane of an old stage gets no tool record, and why. The maintainer's none
plan (2026-11-06, repair queue "Rulings 2026-11-06") splits the reasons in two:

- A reason that breaks the pretraining contract (root `CLAUDE.md`) is a defect of the stage's DSL trace too.
  The stage is held out of every phase that trains its DSL rows until its generator is fixed.
- A lane-local reason (a reader gap, a Lean limit, the band-2 cap, a tool-format limit) leaves the DSL trace
  sound. The stage trains.

This ledger gives every one of the 689 none rows (319 stages) one class from a closed set (§2), checks the class
against draws of the stage, and lists the contract breaks per stage (§4). Over every real stage of bands 2-84 it
also measures duplicate stages, cross-stage conflicts (one question with two targets), and six DSL defects that need
no none row (§6, "Measured DSL triggers"). Every table between
`BEGIN`/`END` markers is written by the tool; do not edit it by hand.

"Held" means: out of Phase A, the Phase B replay and sibling stages, and Phase C (the curriculum's `dsl_holdout:`,
read by `phase_compose`). A held old stage keeps its admitted tool rows in its band's Phase B tool stage, which draws
tool rows only, unless it is held as a duplicate (§7).

Band 85 (85.1-85.5, the GSM8K IR bridge) is not in this ledger's trained set: `configs/runs/smollm2_retired_stages.yaml`
retires it from both SmolLM2 schedules (`retired_by_ruling`, 2026-08-21 rulings 1 and 4). The old schedule still
lists it, because that config also drives the d512 schedules, and the composer drops a retired old stage from every
phase. That fragment, not `retired_parent_stages` (a band-level key of the old config) and not the DSL holdout (a
stage there waits for a generator fix; band 85 waits for nothing), is the home of a stage-level ruling.

### How to rebuild

```sh
# 1. The census, only when a census input moved (the staleness test says so): seeds 1-400 of 1,278 stages (every
#    real stage of bands 2-84 and every deprecated parent there with a generator), difficulty 1.0, the training
#    path (datasets.sample_draw.draw_sample, then ProblemFormatter.format), plus the certification of seeds 1-40
#    (shard_manager's olympiad_certified policy). About 3 min on 2 workers. It writes the draws to
#    ignored/none-ledger/census/ (gitignored) and the measurements to none-ledger.census.json (committed).
flock /tmp/olympiad-phaseB-local-3.lock env OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= \
  ./.venv/bin/python scripts/trace_design/none_ledger.py census --workers 2
# 2. The ledger, the TSV and the holdout fragment: pure functions of the family files, the queue notes, the
#    schedule and none-ledger.census.json. No draw; under 2 s.
./.venv/bin/python scripts/trace_design/none_ledger.py ledger
./.venv/bin/python scripts/trace_design/none_ledger.py check      # exit 1 when a written file is stale
# 3. The spot-check: rows over the classes, drawn afresh on seeds 401-800 (--stage-re for a new wave's rows).
./.venv/bin/python scripts/trace_design/none_ledger.py spotcheck --n 30 --k 3
```

**The staleness gate** (`tests/curriculum/test_none_ledger.py`, normal pytest run, about 2 s). Two parts:

- The family-file part: the ledger, the TSV and the holdout fragment are recomputed from the current family files,
  queue notes and schedule and the committed census measurements, and must equal the committed files. A wave that
  adds, revives or edits a none row fails here until `ledger` is rerun; a new row no rule classifies, a flag with no
  hand check, or a conflict part with no reading makes `ledger` refuse.
- The draw-measured part: `none-ledger.census.json` records a sha256 over its inputs (every file under
  `generators/`, `language/`, `core/`, `vocab/`, `certification/`, `traces/`, plus `datasets/sample_draw.py`,
  `curriculum/stages.py`, every other source file the census workers imported (`input_files`, the executed import
  closure, 356 files), the seeds, the certification seeds, the difficulty and the census version). The test
  recomputes it. A changed generator fails here until the census
  is rerun. A census rerun on the same inputs gives the same JSON (measured: 2026-11-06, two runs, equal).

### Method

1. **Rows.** `tool_records.family.parse_coverage` over every family file; a row is (stage, lane, tool). The §8
   requirement ids the row cites, and the repair-queue entries (`### D-n`, both queue files) whose `Stages` field
   names the stage, are linked in the TSV.
2. **Class.** An ordered rule list (`RULES`, first match wins, 159 rules) maps (stage, lane, tool, note) to a
   class and a reason. I wrote each rule from the row's note and its §8 row, and where the note was unclear or
   claimed no defect (`not built`), from census draws of the lane. A row no rule matches raises; there is no
   default class.
3. **Check.** Per lane, the census gives: the answer count, the modal share, the copy share (the answer's numbers,
   sign dropped, are a subset of the question's numbers; a non-numeric answer counts when its label-stripped text
   is in the question), the form share (the question with numerals folded pairs with one answer in the stage), and
   the template share (the question with math spans and numerals folded pairs with one answer over 3 or more
   distinct questions). `flags()` reports a row whose class contradicts these at fixed anchors (every draw, one
   answer, no draw, any template-fixed draw for a lane-local class). Every flag is resolved: by a new rule, or by an
   `ACCEPTED` entry that states the hand check (65 rows carry one; §3).
4. **Release.** A row whose rule class is `constant` becomes `tool_label` (lane-local) when the DSL lane does not
   confirm it: one DSL answer AND a template that fixes it or one instance, or any `flags()` break measure on the
   lane, or a stage below the instance floor, or a hand reading that the constant is a part of the DSL answer
   (`DSL_CONSTANT_READINGS`: 38.17, 40.6, 40.7, 23.10). Q-DSL W8: a class from a tool lane's label must not hold the
   DSL stage.
5. **Holdout.** A trained stage (old schedule or sibling) with a breaking row, a duplicate stage that is not the
   kept member, a stage a conflict reading holds, or a stage a measured DSL trigger holds (§6) goes in the holdout
   with its classes, D-ids and lanes.

### The rule for a mixed lane

A row has one class. When the row's note gives a real lane-local reason (a reader gap, a tool limit), the class is
that reason, and a DSL defect beside it is a finding, not a hold (§7). When the note claims no defect (`not built`)
or is a fold note, the census decides the class: a lane where a template fixes the answer on a stratum (66.2: 14 of
47 draws; 14.8: 77 of 191) is `constant`, because on those draws the wording decides the answer (STYLE §6.3 judges a
constant over its template group).

### Claim-echo is not held

The archived rulings keep 9.2's claim-echo as deliberate: the answer equals a given because the theorem is an
equality. Six rows have this class (10.6 ×2, 11.8, 14.4, 39.2 ×2). They are not held. They need a ruling if the maintainer
wants the DSL answer weight off a copied value.

### Summary

<!-- BEGIN summary -->
- None rows: 846 over 470 stages.
- Contract breaks: 616 rows over 333 stages (312 of them old-schedule stages).
- Lane-local reasons: 230 rows over 154 stages; 137 of those stages have no breaking row, and 83 of these are old-schedule stages that train (not held).
- Duplicates: 22 groups and covers; 28 held stages are duplicates (26 for that reason only).
- Conflicts: 23 trained stage pairs draw one question with two targets; 22 held stages are in a conflict (19 for that reason only).
- Held out of every DSL phase: 385 trained stages (366 old-schedule, 19 siblings). Old stages trained as DSL 1070 -> 704; siblings 180 -> 161.
- Measured DSL triggers: 67 fire on 67 trained stages; 49 stages held for one (10 for that reason only).
- Constant rows the DSL lane does not confirm (`tool_label`, not held): 4 rows over 4 stages.
- Census inputs digest: `cbbb81a73efe1d0e` (the staleness test recomputes it).
<!-- END summary -->

## 2. Classes

The set is closed (`CLASSES`). "Breaks the contract" is the hold rule.

<!-- BEGIN classes -->
| class | breaks the contract | definition |
|---|---|---|
| tool_label | no | the row's rule class is `constant`, but no DSL measure confirms it: the DSL lane's one answer is a verdict the data decides (no template fixes it, several instances, no `flags` break, the stage above the instance floor, no hand reading of a constant part), so the constant is the tool record's label (Q-DSL W8; `dsl_confirms_constant`) |
| copy | yes | copy or leak: the answer is a value the question prints, or a restatement of printed numbers with nothing computed (an identity instance: a 0 rate, a 0 slope, a scale 1, a full turn) |
| constant | yes | constant label, value or status: the lane answers one value on every draw, or the question's form decides the answer (a template word, a theorem name, a fixture, a kernel status), so no number of the question is read |
| unstated | yes | unstated rule or non-unique answer: the question admits another answer or trace (a tie-break, a sign, a root, a reading order), names no target or object, hides a parameter, or has a vacuous premise |
| unasked | yes | unasked field: the answer adds a field the question does not ask for |
| mismatch | yes | the DSL answer does not answer the question as written: a wrong value, another target, an asked part missing, or an object that cannot exist |
| meta | yes | meta answer: a route, theorem, method or construction name; selection is RL's job (root CLAUDE.md, the pretraining contract) |
| reader | no | reader gap: the transcriber cannot read the question's data; the DSL is not at fault |
| lean_cannot | no | Lean cannot state the answer (total functions, a type error, a spelling no statement pins); the DSL answer varies with the instance |
| comparator | no | no comparator type reads the answer's form (a condition, written precision); the DSL answer is computed |
| cap | no | band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the DSL pass teaches the arithmetic |
| tool_structure | no | a tool-format limit: lane-block or slot structure, or an op or library call the compiler lacks |
| branch | no | a constant-answer lane whose question form is shared with other answers of the stage, so the instance decides (STYLE §6.3: constant is judged over the template group) |
| claim_echo | no | the answer equals a given because the stage's theorem is an equality; the archived rulings keep 9.2's claim-echo as deliberate |
| not_built | no | no tool record built yet (pilot scope); the row claims no defect and the census checks show none |
| duplicate_row | no | the row names its stage a duplicate of another stage; the hold, if any, comes from the measured duplicate groups (§6), not from the row |
| other | no | other, with the reason in the row |
<!-- END classes -->

### Counts

<!-- BEGIN counts -->
| class | breaks the contract | rows | stages |
|---|---|---|---|
| tool_label | no | 4 | 4 |
| copy | yes | 73 | 43 |
| constant | yes | 156 | 106 |
| unstated | yes | 286 | 169 |
| unasked | yes | 31 | 21 |
| mismatch | yes | 29 | 17 |
| meta | yes | 41 | 11 |
| reader | no | 44 | 43 |
| lean_cannot | no | 5 | 3 |
| comparator | no | 8 | 2 |
| cap | no | 40 | 17 |
| tool_structure | no | 30 | 16 |
| branch | no | 5 | 5 |
| claim_echo | no | 6 | 4 |
| not_built | no | 64 | 41 |
| duplicate_row | no | 12 | 12 |
| other | no | 12 | 11 |
| **all** |  | 846 | 470 |
<!-- END counts -->

## 3. Flags and their hand checks

A flag is a contradiction between a row's class and its census measures. `ACCEPTED (...)` gives the hand check that keeps the class.

<!-- BEGIN flags -->
| stage | lane | tool | class | flag |
|---|---|---|---|---|
| 5.11.3 | func_domain_sqrt_zero | python | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 6.21.1 | model_percent_zero_rate | python | copy | ACCEPTED (copy: the answer is the stated value with `.00` (`10,000` -> `10,000.00`); the measure reads `10000.00` as another numeral): copy, but the copy measure finds no draw that prints the answer |
| 6.21.2 | exp_growth_zero_rate | python | copy | ACCEPTED (copy: the answer is the stated value with `.00` (`10,000` -> `10,000.00`); the measure reads `10000.00` as another numeral): copy, but the copy measure finds no draw that prints the answer |
| 6.21.2 | exp_decay_time_zero | python | copy | ACCEPTED (copy: the answer is the stated value with `.00` (`10,000` -> `10,000.00`); the measure reads `10000.00` as another numeral): copy, but the copy measure finds no draw that prints the answer |
| 10.9 | diameter_endpoints | lean | copy | ACCEPTED (copy: `(−r,0), (r,0)` adds the numeral 0, which the question does not print): copy, but the copy measure finds no draw that prints the answer |
| 14.4 | zero_from_additivity | lean | branch | ACCEPTED (branch: the answer is the numeral the asked instance prints (f(0) = 0, f(1) = 0 -> 0, n = 1 -> 1), but the form is shared with lanes that answer otherwise, so the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (branch: the answer is the numeral the asked instance prints (f(0) = 0, f(1) = 0 -> 0, n = 1 -> 1), but the form is shared with lanes that answer otherwise, so the instance decides): lane-local class, but a template fixes the answer on 65% of the lane's draws |
| 14.5 | zero_solution_degeneracy | lean | branch | ACCEPTED (branch: the answer is the numeral the asked instance prints (f(0) = 0, f(1) = 0 -> 0, n = 1 -> 1), but the form is shared with lanes that answer otherwise, so the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (branch: the answer is the numeral the asked instance prints (f(0) = 0, f(1) = 0 -> 0, n = 1 -> 1), but the form is shared with lanes that answer otherwise, so the instance decides): lane-local class, but a template fixes the answer on 77% of the lane's draws |
| 14.6 | compose_two_tables | lean | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 14.6 | iterate_finite_table | lean | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 14.6 | fixed_point_orbit | lean | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 14.6 | inverse_table_lookup | lean | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 14.8 | affine_degeneracy_branch | lean | constant | ACCEPTED (constant on a template stratum (66.2: one template of three; 14.8: the degenerate-verdict templates); the other templates are shared, so the form measure finds no single answer): constant, but the lane has several answers and the form does not decide them all |
| 15.12 | formula | none | tool_structure | ACCEPTED (the template stratum is `# balls into 0 boxes` -> 0: the printed 0 decides, a numeral of the instance, not a word of the template): lane-local class, but a template fixes the answer on 19% of the lane's draws |
| 15.12 | edge | none | tool_structure | ACCEPTED (the template stratum is `# balls into 0 boxes` -> 0: the printed 0 decides, a numeral of the instance, not a word of the template): lane-local class, but a template fixes the answer on 15% of the lane's draws |
| 15.12 | small_oracle | none | tool_structure | ACCEPTED (the template stratum is `# balls into 0 boxes` -> 0: the printed 0 decides, a numeral of the instance, not a word of the template): lane-local class, but a template fixes the answer on 15% of the lane's draws |
| 15.12 | witness | none | tool_structure | ACCEPTED (the template stratum is `# balls into 0 boxes` -> 0: the printed 0 decides, a numeral of the instance, not a word of the template): lane-local class, but a template fixes the answer on 12% of the lane's draws |
| 15.15 | formula | none | tool_structure | ACCEPTED (the row's tool reason stands; BESIDE it the DSL has a constant stratum (a finding, not held): `expected number of fixed points` -> 1 on 62 of 400 draws, the lane 15.2 once removed as a constant (strategy.py docstring)): lane-local class, but a template fixes the answer on 19% of the lane's draws |
| 15.15 | edge | none | tool_structure | ACCEPTED (the row's tool reason stands; BESIDE it the DSL has a constant stratum (a finding, not held): `expected number of fixed points` -> 1 on 62 of 400 draws, the lane 15.2 once removed as a constant (strategy.py docstring)): lane-local class, but a template fixes the answer on 15% of the lane's draws |
| 15.15 | small_oracle | none | tool_structure | ACCEPTED (the row's tool reason stands; BESIDE it the DSL has a constant stratum (a finding, not held): `expected number of fixed points` -> 1 on 62 of 400 draws, the lane 15.2 once removed as a constant (strategy.py docstring)): lane-local class, but a template fixes the answer on 15% of the lane's draws |
| 15.15 | witness | none | tool_structure | ACCEPTED (the row's tool reason stands; BESIDE it the DSL has a constant stratum (a finding, not held): `expected number of fixed points` -> 1 on 62 of 400 draws, the lane 15.2 once removed as a constant (strategy.py docstring)): lane-local class, but a template fixes the answer on 12% of the lane's draws |
| 16.12 | n_equals_one | lean | branch | ACCEPTED (branch: the answer is the numeral the asked instance prints (f(0) = 0, f(1) = 0 -> 0, n = 1 -> 1), but the form is shared with lanes that answer otherwise, so the instance decides): lane-local class, but the answer is printed in the question on every draw |
| 23.4 | n_equals_one | lean | branch | ACCEPTED (branch: the answer is the numeral the asked instance prints (f(0) = 0, f(1) = 0 -> 0, n = 1 -> 1), but the form is shared with lanes that answer otherwise, so the instance decides): lane-local class, but the answer is printed in the question on every draw |
| 23.10 | obstruct | python | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 18.2 | chain_dependency_graph | lean | reader | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 18.7 | mod3_branch_coverage_atom | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 18.7 | mod4_branch_coverage_atom | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 18.7 | mod6_branch_coverage_atom | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 18.7 | parity_branch_coverage_atom | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 18.10 | core | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 18.10 | edge | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 18.16 | core | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 18.16 | edge | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 19.15 | core | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 19.15 | edge | lean | copy | ACCEPTED (copy: {0, …, m − 1} restates the one stated m; its numerals are not printed): copy, but the copy measure finds no draw that prints the answer |
| 25.2 | core | lean | tool_structure | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 25.4 | core | lean | lean_cannot | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 28.15 | formal | lean | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 31.1 | finite_sample_space_probability | none | tool_structure | ACCEPTED (the instance decides (A ⊄ Ω, a 2-element domain into a 3-element codomain, an absorbing DFA state, a valid Z_6 table): few instances with the same letters and folded numerals, not a template word): lane-local class, but a template fixes the answer on 2% of the lane's draws |
| 34.6 | logic_classification | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 35.4 | map_classification | none | not_built | ACCEPTED (the instance decides (A ⊄ Ω, a 2-element domain into a 3-element codomain, an absorbing DFA state, a valid Z_6 table): few instances with the same letters and folded numerals, not a template word): lane-local class, but a template fixes the answer on 5% of the lane's draws |
| 35.9 | hasse_diagram_lite | none | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 35.12 | finite_automata_lite | none | tool_structure | ACCEPTED (the instance decides (A ⊄ Ω, a 2-element domain into a 3-element codomain, an absorbing DFA state, a valid Z_6 table): few instances with the same letters and folded numerals, not a template word): lane-local class, but a template fixes the answer on 4% of the lane's draws |
| 35.13 | discrete_structures_proof_assembly | none | not_built | ACCEPTED (the instance decides (A ⊄ Ω, a 2-element domain into a 3-element codomain, an absorbing DFA state, a valid Z_6 table): few instances with the same letters and folded numerals, not a template word): lane-local class, but a template fixes the answer on 5% of the lane's draws |
| 38.4 | abstract_group_38_4 | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.4 | abstract_group_38_4_edge | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.6 | abstract_group_38_6_edge | python | not_built | ACCEPTED (the instance decides (A ⊄ Ω, a 2-element domain into a 3-element codomain, an absorbing DFA state, a valid Z_6 table): few instances with the same letters and folded numerals, not a template word): lane-local class, but a template fixes the answer on 4% of the lane's draws |
| 38.10 | abstract_group_38_10 | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.10 | abstract_group_38_10_edge | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.11 | abstract_group_38_11 | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.11 | abstract_group_38_11_edge | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.12 | abstract_group_38_12 | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.12 | abstract_group_38_12_edge | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.16 | abstract_group_38_16 | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.16 | abstract_group_38_16_edge | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.17 | abstract_group_38_17 | python | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 38.17 | abstract_group_38_17_edge | python | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 38.18 | abstract_group_38_18 | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 38.18 | abstract_group_38_18_edge | python | not_built | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 40.6 | abstract_algebra_assembly_40_6 | lean | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 40.6 | abstract_algebra_assembly_40_6_edge | lean | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 40.7 | abstract_algebra_assembly_40_7 | lean | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 40.7 | abstract_algebra_assembly_40_7_edge | lean | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 50.3.3 | rounded_closure_50_3_3 | lean | copy | ACCEPTED (copy: the answer is the value of the `(p−1)` the question writes, a numeral it does not print): copy, but the copy measure finds no draw that prints the answer |
| 55.2 | rounded_closure_55_2 | lean | reader | ACCEPTED (the instance decides: a graph on 6 vertices with 7 or 8 edges is often connected, so 6 vertices are reachable on a few wordings; no template word fixes it): lane-local class, but a template fixes the answer on 5% of the lane's draws |
| 68.4 | perfect_matching | python | constant | ACCEPTED (a fixture: 2 instances (`edges L1R1,L1R2,L2R2` and `…,L2R1`), each with its one answer; the class names the fixture): constant, but the lane has several answers and the form does not decide them all |
| 68.5 | set_cover | python | reader | ACCEPTED (a lookup or a transform over printed data (a 3-entry table, a stated option list, the pairs of R, a group of order ≤ 12, a hypothesis list, a minimum set cover over named sets): every answer numeral is printed, yet the answer is computed): lane-local class, but the answer is printed in the question on every draw |
| 72.2 | verified_goal_72_2 | lean | other | ACCEPTED (read 2026-11-07: the printed answer is the menu `Answer continuous, removable or jump.` (W-DSLB); the class follows from the stated one-sided limits and f(a)): lane-local class, but the answer is printed in the question on every draw |
| 72.8 | verified_goal_72_8 | lean | other | ACCEPTED (read 2026-11-07: the printed answer is the menu `Answer continuous, removable or jump.` (W-DSLB); the class follows from the stated one-sided limits and f(a)): lane-local class, but the answer is printed in the question on every draw |
| 72.13 | verified_goal_sibling_72_13 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but a template fixes the answer on 96% of the lane's draws |
| 72.14 | verified_goal_sibling_72_14 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but a template fixes the answer on 74% of the lane's draws |
| 73.13 | verified_goal_sibling_73_13 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but a template fixes the answer on 2% of the lane's draws |
| 75.9 | verified_goal_sibling_75_9 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but a template fixes the answer on 6% of the lane's draws |
| 75.10 | verified_goal_sibling_75_10 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but a template fixes the answer on 1% of the lane's draws |
| 75.11 | verified_goal_sibling_75_11 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but the answer is printed in the question on every draw |
| 75.14 | verified_goal_sibling_75_14 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but a template fixes the answer on 1% of the lane's draws |
| 75.15 | verified_goal_sibling_75_15 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but a template fixes the answer on 19% of the lane's draws |
| 75.16 | verified_goal_sibling_75_16 | lean | reader | ACCEPTED (reader rows (W-VB72), read 2026-11-07: the printed answer is the question's own answer menu (`compact or not_compact`, `inf_att=true/false`, `accept or reject`, the bit 0/1), and the forms that fix it keep data the fold does not remove: an interval's brackets (a closed end is attained, the definition), `accept=none`, a clause's literal structure; the instance decides): lane-local class, but the answer is printed in the question on every draw |
| 78.19 | verified_goal_sibling_78_19 | python | constant | ACCEPTED (constant on a part, or on a field: one answer per letter (5.11.3), 3 on every m = 4 draw (23.10), a constant `stab=1` with the orbit a copy of n (38.17, 40.6), the constant `6=1+3+2` (40.7), 2 fixed targets (28.15), the constant `H=1` beside a varying index (78.19); the class names the field, not the whole answer): constant, but the lane has several answers and the form does not decide them all |
| 81.10 | verified_goal_sibling_81_10 | lean | reader | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but a template fixes the answer on 34% of the lane's draws |
| 81.11 | verified_goal_sibling_81_11 | lean | reader | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but a template fixes the answer on 54% of the lane's draws |
| 81.12 | verified_goal_sibling_81_12 | lean | other | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but a template fixes the answer on 100% of the lane's draws |
| 81.13 | verified_goal_sibling_81_13 | lean | reader | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but a template fixes the answer on 30% of the lane's draws |
| 81.14 | verified_goal_sibling_81_14 | lean | reader | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but a template fixes the answer on 2% of the lane's draws |
| 81.15 | verified_goal_sibling_81_15 | lean | reader | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw; ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but a template fixes the answer on 23% of the lane's draws |
| 82.12 | verified_goal_sibling_82_12 | lean | other | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw |
| 82.13 | verified_goal_sibling_82_13 | lean | tool_structure | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw |
| 82.16 | verified_goal_sibling_82_16 | lean | tool_structure | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw |
| 84.12 | verified_goal_sibling_84_12 | lean | other | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw |
| 84.18 | verified_goal_sibling_84_18 | lean | other | ACCEPTED (W-VB80 rows, read 2026-11-07: the printed answer is the question's own menu (`Answer connected or disconnected`, `applies or blocked`, `functorial or violated`) or the two entries a pairing reads off its printed maps (82.12); the forms that fix the answer keep the structure the verdict is about (a one-interval X is connected, both brackets closed is compact, a graph's edges, a topology's open sets); the instance decides): lane-local class, but the answer is printed in the question on every draw |
<!-- END flags -->

## 4. Contract breaks per stage

Every stage with a breaking row. "Share" is the share of the stage's census draws in a breaking lane.

<!-- BEGIN breaks -->
| stage | classes | breaking lanes (tool) | D-ids | share of the stage's draws | trained (held) |
|---|---|---|---|---|---|
| 5.10.3 | copy | write_line_zero_slope (python) |  | 0.17 | yes |
| 5.10.4 | constant | parallel_zero_slope (python) |  | 0.17 | yes |
| 5.11.3 | constant, copy | func_domain_simple_boundary (python); func_domain_simple_positive (python); func_domain_simple_negative (python); func_domain_sqrt_positive (python); func_domain_sqrt_zero (python); func_domain_sqrt_negative (python) | D-36 | 0.76 | yes |
| 6.10.1 | constant | log_one (python); log_base (python) |  | 0.15 | yes |
| 6.10.2 | constant | log_one (python); log_base (python) |  | 0.15 | yes |
| 6.10.3 | constant | log_one (python); log_base (python) |  | 0.15 | yes |
| 6.10.4 | constant | unit_coefficient (python); minus_unit_coefficient (python); zero_solution (python) |  | 0.21 | yes |
| 6.12.2 | copy | zero_radius (python); center_zero (python) | D-45 | 0.18 | yes |
| 6.12.3 | copy | less_than_center_zero (python); greater_than_center_zero (python) | D-45 | 0.22 | yes |
| 6.13.2 | constant | literal_root_unit (python) | D-70 | 0.23 | yes |
| 6.15.3 | copy | geom_ratio_one (python) | D-35 | 0.20 | yes |
| 6.21.1 | constant, copy | model_percent_zero_rate (python); model_work_boundary_pair (python); model_mixture_zero_percent (python) | D-60 | 0.30 | yes |
| 6.21.2 | copy | exp_growth_zero_rate (python); exp_decay_time_zero (python) | D-31 D-51 | 0.40 | yes |
| 6.22.1 | unstated | sci_product (python); sci_power (python); sci_quotient (python) | D-35 | 1.00 | yes |
| 7.2 | copy | hidden_factorization_domain_cancel_7_2 (python) | D-7 D-84 | 0.23 | yes |
| 7.5 | copy | bounding_inequality_upper_7_5 (python) | D-7 | 0.25 | yes |
| 7.6 | copy | parameter_cases_7_6 (python); parameter_cases_denominator_7_6 (python); parameter_cases_zero_factor_7_6 (python); parameter_cases_quadratic_drop_7_6 (python) | D-7 D-84 | 1.00 | yes |
| 8.3 | constant | consecutive_gcd (python) |  | 0.37 | yes |
| 9.1 | constant | equiangular_check (lean) |  | 0.12 | yes |
| 9.2 | constant, meta | perpendicular_transversal (lean); construct_parallel_copy (lean) | D-30 | 0.15 | yes |
| 9.3 | constant | equilateral_boundary (lean) | D-30 | 0.12 | yes |
| 9.4 | constant | near_boundary_projection (lean) |  | 0.12 | yes |
| 9.7 | constant | reject_non_special_angles (lean) |  | 0.08 | yes |
| 9.8 | constant | near_boundary_surd (lean) |  | 0.12 | yes |
| 10.1 | constant | diameter_right_angle (lean) |  | 0.12 | yes |
| 10.4 | copy | equal_chord_halves (lean); near_boundary_chord (lean) | D-83 | 0.22 | yes |
| 10.5 | constant | unit_near_segment (lean); whole_from_fractional_power (lean) | D-83 | 0.26 | yes |
| 10.6 | constant | reject_different_points (lean); reject_secant_pair (lean) | D-83 | 0.25 | yes |
| 10.7 | constant, copy, meta | unit_power_boundary (lean); fractional_power_segment (lean); construct_radical_axis (lean) | D-83 | 0.36 | yes |
| 10.8 | constant | semicircle_difference (lean); near_equal_arcs (lean) | D-83 | 0.23 | yes |
| 10.9 | copy | diameter_endpoints (lean) | D-83 | 0.12 | yes |
| 10.10 | constant | reject_degree_angle_in_radian_formula (lean); reject_mixed_degree_radian_law (lean) | D-83 | 0.12 | yes |
| 10.11 | constant | reject_deg_in_trig (lean) | D-83 | 0.14 | yes |
| 10.12 | constant | sin_zero_axis (lean); coterminal_full_turn (lean); identity_unit_circle (lean); identity_tan_sec (lean); tan_undefined_pi_half (lean) | D-83 | 0.48 | yes |
| 10.13 | constant | arc_length_zero (lean); slope_angle_vertical (lean) | D-83 | 0.18 | yes |
| 11.1 | constant | ceva_reject_sideline_precondition (lean); ceva_unit_ratio_boundary (lean) |  | 0.23 | yes |
| 11.2 | constant, mismatch | menelaus_reject_noncollinear_precondition (lean); menelaus_unit_boundary (lean) |  | 0.23 | yes |
| 11.3 | constant | reject_off_median_point (lean) |  | 0.12 | yes |
| 11.4 | constant, copy | origin_boundary_case (lean); vertical_horizontal_intersection (lean) |  | 0.23 | yes |
| 11.6 | copy, meta | complex_unit_rotation (lean); reject_nonorigin_rotation (lean); rotate_360 (lean) |  | 0.25 | yes |
| 11.8 | constant | reject_missing_cyclic_precondition (lean); square_ptolemy_check (lean) |  | 0.23 | yes |
| 11.9 | constant | midpoint_precondition_branch (lean) |  | 0.12 | yes |
| 11.10 | constant, unstated | equal_mass_boundary (lean); recover_masses (lean); reject_unbalanced_ratio (lean); reject_zero_mass (lean) |  | 0.51 | yes |
| 11.11 | constant, copy, meta | identity_scale (lean); reject_unmatched_centers (lean); reject_zero_radius (lean) |  | 0.36 | yes |
| 11.12 | constant | fixed_point (lean); reject_negative_radius (lean); reject_zero_center (lean) |  | 0.37 | yes |
| 11.13 | constant, meta | construct_bisector (lean); reject_zero_side (lean) |  | 0.26 | yes |
| 11.14 | meta | angle_bisector_ratio (lean); ceva_concurrency (lean); cyclic_quadrilateral_opposite_angles (lean); intersecting_chords_power (lean); menelaus_collinearity (lean); radical_axis_equal_powers (lean); similarity (lean) |  | 1.00 | yes |
| 11.15 | meta | altitude_witness (lean); angle_bisector_witness (lean); angle_chase_parallel_witness (lean); circumcircle_witness (lean); median_parallel_witness (lean); perpendicular_bisector_witness (lean); reject_unneeded_circle (lean); reject_wrong_construction (lean) |  | 1.00 | yes |
| 11.17 | constant, copy | interval_empty (lean); locus_line (lean) |  | 0.10 | yes |
| 11.18 | copy | rect_components (lean) |  | 0.11 | yes |
| 11.19 | constant | cauchy_schwarz_check (lean); projection_zero_reject (lean) | D-31 | 0.13 | yes |
| 12.5 | copy | all_real_boundary (lean); no_solution_boundary (lean) | D-84 | 1.00 | yes |
| 13.14 | constant | edge (lean); distractor (lean); boundary (lean); denominator (lean); equality (lean); core (lean); zero_scale (lean) |  | 1.00 | yes |
| 13.16 | meta | edge (lean); distractor (lean); boundary (lean); denominator (lean); equality (lean); core (lean); zero_scale (lean) |  | 1.00 | yes |
| 14.5 | constant | nonzero_f0_forced (lean) |  | 0.10 | yes |
| 14.7 | constant | domain_gap_reject (lean) |  | 0.14 | yes |
| 14.8 | constant | affine_degeneracy_branch (lean) |  | 0.48 | yes |
| 14.16 | meta | domain (lean); core (lean); degenerate (lean); finite (lean); edge (lean); surj (lean); reject (lean); unique (lean) |  | 1.00 | yes |
| 16.1 | unstated | sum_two_squares_obstruction (python) |  | 0.33 | yes |
| 16.2 | constant | zero_valuation_invalid (python); lte_precondition_invalid (python) |  | 0.48 | yes |
| 16.4 | constant | squarefree_descent (python); zero_measure_reject (python); coprime_squarefree_descent (python); square_multiplier_reject (python) |  | 1.00 | yes |
| 16.5 | constant | nonmonic_gate_reject (python) | D-52 D-68 | 0.23 | yes |
| 16.6 | constant | coprime_linear_gate (python) |  | 0.24 | yes |
| 16.7 | constant | modular_inverse_blocked (python); incompatible_non_coprime_crt (python) | D-49 D-68 | 0.38 | yes |
| 16.8 | unstated | sum_two_squares_representation (python) |  | 0.24 | yes |
| 16.18 | meta | choose_valuation (lean); choose_crt (lean); choose_residue (lean); choose_inverse (lean) |  | 1.00 | yes |
| 18.2 | copy, unstated | branch_merge_dependency_graph (lean); cycle_reject_dependency_graph (lean); diamond_dependency_graph (lean) | D-82 | 0.73 | yes |
| 18.7 | copy | mod3_branch_coverage_atom (lean); mod4_branch_coverage_atom (lean); mod6_branch_coverage_atom (lean); parity_branch_coverage_atom (lean) | D-82 | 1.00 | yes |
| 18.10 | copy | core (lean); edge (lean) | D-82 | 1.00 | yes |
| 18.16 | copy | core (lean); edge (lean) | D-82 | 1.00 | yes |
| 19.11 | unstated | core (lean); edge (lean) | D-87 | 1.00 | yes |
| 19.12 | copy | core (lean); edge (lean) | D-87 | 1.00 | yes |
| 19.13 | unstated | core (lean); edge (lean) | D-21 D-87 | 1.00 | yes |
| 19.15 | copy | core (lean); edge (lean) | D-87 | 1.00 | yes |
| 19.16 | unstated | core (lean); edge (lean) | D-87 | 1.00 | yes |
| 20.1 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.2 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.3 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.4 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.5 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.6 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.7 | constant | core (none); edge (none); precondition (none); case_split (none); witness (none); boundary (none) |  | 1.00 | yes |
| 20.8 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.9 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.10 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.11 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.12 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.13 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.14 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 20.15 | unstated | core (none); precondition (none); case_split (none); witness (none); boundary (none) | D-37 | 0.82 | yes |
| 21.7 | mismatch | complete_quadrilateral (lean); triangle_sides (lean) | D-88 | 1.00 | yes |
| 22.1 | mismatch | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 22.4 | unstated | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 22.5 | mismatch | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 22.6 | unstated | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 22.7 | unstated | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 22.8 | unstated | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 22.9 | unstated | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 22.10 | unstated | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 22.11 | unstated | domain (lean); equality (lean); reject (lean) | D-85 | 1.00 | yes |
| 22.12 | unstated | core (lean); edge (lean); domain (lean); equality (lean); reject (lean); assembly (lean) | D-85 | 1.00 | yes |
| 23.7 | unstated | even_descent (lean); squarefree_descent (lean); coprime_descent (lean); residue_descent (lean) | D-25 | 1.00 | yes |
| 23.10 | constant, copy | prime_3_mod4_obstruct (lean); residue_sum_obstruct (lean); obstruct (python); prime_3_mod4_obstruct (python); residue_sum_obstruct (python) | D-25 D-79 | 0.76 | yes |
| 24.9 | mismatch | core (lean) |  | 1.00 | yes |
| 25.11 | copy | core (lean) |  | 1.00 | yes |
| 26.4 | constant | core (lean) |  | 1.00 | yes |
| 26.6 | copy | core (lean) |  | 1.00 | yes |
| 26.8 | copy | core (lean) |  | 1.00 | yes |
| 27.3 | constant | angle_invariance (lean) | D-72 | 0.30 | yes |
| 27.7 | constant | similar_reflect (lean); similar_direct (lean); congruent_direct (lean); congruent_reflect (lean) |  | 1.00 | yes |
| 27.9 | meta | ptolemy (lean); stewart (lean) |  | 1.00 | yes |
| 27.10 | constant | core (lean) |  | 1.00 | yes |
| 28.3 | copy | case (lean); contradiction (lean); core (lean); edge (lean); formal (lean); repair (lean) | D-86 | 1.00 | yes |
| 28.14 | constant | core (lean); edge (lean) | D-86 | 1.00 | yes |
| 28.15 | constant | formal (lean) | D-86 | 1.00 | yes |
| 29.1 | constant | z3_arithmetic_leaf_artifact (lean) | D-86 | 1.00 | yes |
| 29.2 | constant | z3_branch_artifact (lean) | D-86 | 1.00 | yes |
| 29.3 | constant | z3_contradiction_artifact (lean) | D-86 | 1.00 | yes |
| 29.4 | constant | lean_statement_parse_artifact (lean) | D-86 | 1.00 | yes |
| 29.5 | constant | lean_theorem_skeleton_artifact (lean) | D-86 | 1.00 | yes |
| 29.6 | constant | lean_checked_proof_reference (lean) | D-86 | 1.00 | yes |
| 29.7 | constant | cross_oracle_lean_leaf (lean) | D-86 | 1.00 | yes |
| 29.8 | constant | autoformalization_rejection_artifact (lean) | D-86 | 1.00 | yes |
| 29.9 | constant | formal_artifact_manifest (lean) | D-86 | 1.00 | yes |
| 29.10 | constant | c4_proof_assembly (lean) | D-86 | 1.00 | yes |
| 33.1 | unasked | stage33_linear_independence (python); stage33_linear_independence_edge (python) |  | 1.00 | yes |
| 33.5 | unasked | stage33_eigenvector (python); stage33_eigenvector_edge (python) |  | 1.00 | yes |
| 33.6 | unasked | stage33_diagonalization (python); stage33_diagonalization_edge (python) |  | 1.00 | yes |
| 33.11 | unasked | stage33_positive_definite (python); stage33_positive_definite_edge (python) |  | 1.00 | yes |
| 33.12 | mismatch | stage33_concept_assembly (python); stage33_concept_assembly_edge (python) |  | 1.00 | yes |
| 33.13 | constant | stage33_symmetric_eigenvalues_edge (lean); stage33_symmetric_eigenvalues_edge (python) |  | 0.19 | yes |
| 33.15 | unstated | stage33_normalized_eigenvector (lean); stage33_normalized_eigenvector (python); stage33_normalized_eigenvector_edge (lean); stage33_normalized_eigenvector_edge (python) |  | 1.00 | yes |
| 34.8 | unasked | finite_quantifiers (python) |  | 1.00 | yes |
| 35.8 | unasked | partial_orders (none) |  | 1.00 | yes |
| 36.11 | unstated | stage36_geometric_series (lean); stage36_geometric_series_edge (lean) |  | 1.00 | yes |
| 36.12 | unstated | stage36_epsilon_atom (lean); stage36_epsilon_atom_edge (lean) |  | 1.00 | yes |
| 37.2 | constant | stage37_cross_entropy_edge (lean) |  | 0.19 | yes |
| 37.4 | constant | stage37_kl_divergence_edge (lean) |  | 0.19 | yes |
| 37.6 | mismatch | stage37_standardization_edge (python) |  | 0.19 | yes |
| 37.7 | constant | stage37_linear_regression_edge (lean) |  | 0.19 | yes |
| 37.11 | constant | stage37_confusion_metrics_edge (python) |  | 0.19 | yes |
| 38.9 | unasked | abstract_group_38_9 (python); abstract_group_38_9_edge (python) | D-1 | 1.00 | yes |
| 38.13 | unasked | abstract_group_38_13 (python); abstract_group_38_13_edge (python) | D-1 | 1.00 | yes |
| 38.15 | unasked | abstract_group_38_15 (python); abstract_group_38_15_edge (python) |  | 1.00 | yes |
| 38.17 | constant | abstract_group_38_17 (python); abstract_group_38_17_edge (python) |  | 1.00 | yes |
| 40.6 | constant | abstract_algebra_assembly_40_6 (lean); abstract_algebra_assembly_40_6_edge (lean) |  | 1.00 | yes |
| 40.7 | constant | abstract_algebra_assembly_40_7 (lean); abstract_algebra_assembly_40_7_edge (lean) |  | 1.00 | yes |
| 41.2 | unstated | rounded_closure_41_2 (lean) |  | 1.00 | yes |
| 42.2 | unasked | rounded_closure_42_2 (lean) |  | 1.00 | yes |
| 43.1 | unstated | rounded_closure_43_1 (lean) |  | 1.00 | yes |
| 46.4 | unstated | rounded_closure_46_4 (lean) | D-21 | 1.00 | yes |
| 47.4 | copy | rounded_closure_47_4 (lean) |  | 1.00 | yes |
| 47.6 | unstated | rounded_closure_47_6 (lean) |  | 1.00 | yes |
| 50.3.3 | copy | rounded_closure_50_3_3 (lean) |  | 1.00 | yes |
| 50.3.4 | unstated | rounded_closure_50_3_4 (lean) |  | 1.00 | yes |
| 50.4 | unstated | rounded_closure_50_4 (lean) |  | 1.00 | yes |
| 50.5 | unstated | rounded_closure_50_5 (lean) |  | 1.00 | yes |
| 52.6 | copy | rounded_closure_52_6 (lean) |  | 1.00 | no (no schedule trains it) |
| 52.6.3 | unasked | rounded_closure_52_6_3 (lean) |  | 1.00 | yes |
| 52.6.4 | mismatch | rounded_closure_52_6_4 (lean) |  | 1.00 | yes |
| 53.5 | mismatch | rounded_closure_53_5 (lean) |  | 1.00 | yes |
| 54.2 | mismatch | rounded_closure_54_2 (lean) |  | 1.00 | no (no schedule trains it) |
| 55.5.3 | unstated | rounded_closure_55_5_3 (lean) |  | 1.00 | yes |
| 60.2.1 | copy | verified_goal_60_2_1 (lean) |  | 1.00 | yes |
| 61.4 | mismatch | verified_goal_61_4 (lean) |  | 1.00 | yes |
| 62.2 | unstated | verified_goal_62_2_proof_assembly (lean) |  | 1.00 | no (no schedule trains it) |
| 63.2 | copy | boundary_wrap (lean) |  | 0.30 | yes |
| 63.3 | constant | arc_length_zero (python) |  | 0.12 | yes |
| 63.4 | constant | sector_area_zero (python) |  | 0.12 | yes |
| 64.1 | constant | zero_point_reject (lean) |  | 0.11 | yes |
| 64.2 | constant | coincident_reject (python) |  | 0.10 | yes |
| 64.3 | constant | duplicate_undefined (python) |  | 0.24 | yes |
| 64.5 | constant | center_undefined (python) |  | 0.09 | yes |
| 64.6 | constant | pole_infinity (lean) |  | 0.10 | yes |
| 64.10 | constant | boundary_conversion_reject (python) |  | 0.07 | yes |
| 64.11 | constant, copy, unstated | sphere_parameter_point (python); degenerate_cone (python); sphere_tangent_plane (python) |  | 0.45 | yes |
| 64.13 | unstated | projective_parallel_verdict (python) |  | 0.23 | yes |
| 65.1 | constant | reciprocal_empty_gate (lean) | D-27 D-71 | 0.25 | yes |
| 65.6 | constant | assembly_infeasible_gate (lean) | D-27 | 0.24 | yes |
| 66.2 | constant | affine_convex_gate (lean) |  | 0.12 | yes |
| 66.4 | constant | absolute_zero_subgradient (lean) | D-27 | 0.27 | yes |
| 66.6 | constant | assembly_empty_convex_domain (lean) | D-27 D-71 | 0.23 | yes |
| 67.1 | constant, copy | singular_constraint_gate (lean); two_candidate_constraint (lean) |  | 0.48 | yes |
| 67.2 | constant, copy | inactive_upper_bound (lean); infeasible_gate (lean) |  | 0.48 | yes |
| 67.3 | constant, unstated | infeasible_polytope (lean); tie_edge (lean); unbounded_ray (lean) |  | 0.73 | yes |
| 67.4 | constant, unstated | dual_infeasible_gate (lean); min_lower_bound (lean); tight_upper_bound (lean) | D-11 | 0.73 | yes |
| 67.5 | constant, copy, unstated | degenerate_face (lean); min_lp_match (lean); zero_objective (lean) |  | 0.73 | yes |
| 67.6 | constant, unstated | infeasible_assembly (lean); lp_dual_vertex_assembly (lean) |  | 0.48 | yes |
| 68.1 | unasked, unstated | coin_counterexample (lean); interval_schedule (lean); weight_independence (lean) |  | 0.76 | yes |
| 68.2 | constant | negative_cycle (python); unreachable_target (python) |  | 0.48 | yes |
| 68.3 | constant, unstated | disconnected_graph (python); kruskal_tie (python) |  | 0.49 | yes |
| 68.4 | constant, unasked, unstated | assignment_3x3 (python); assignment_tie (python); impossible_perfect (python); perfect_matching (python) |  | 1.00 | yes |
| 68.5 | constant, unasked, unstated | binary_infeasible (python); binary_knapsack (python); lp_relaxation_gap (python) |  | 0.75 | yes |
| 68.6 | constant, unstated | exact_cover_infeasible (python); max_cut (python); vertex_cover_matching_bound (python) |  | 0.75 | yes |
| 69.1 | copy | stage69_gradient_descent_one_step (lean); stage69_gradient_descent_zero_step (lean) |  | 0.24 | yes |
| 69.2 | constant | stage69_newton_flat_cubic (lean); stage69_newton_zero_hessian (lean) |  | 0.15 | yes |
| 69.3 | constant | stage69_conditioning_singular (lean) |  | 0.15 | yes |
| 69.4 | constant | stage69_least_squares_rank_zero (lean) |  | 0.12 | yes |
| 69.5 | constant, unstated | stage69_logistic_ce (lean); stage69_logistic_ce_half_prob (lean); stage69_logistic_ce_label_zero (lean); stage69_logistic_ce_log_zero (lean); stage69_logistic_ce_perfect (lean) |  | 1.00 | yes |
| 69.6 | copy | stage69_regularization_zero_lambda (lean) |  | 0.07 | yes |
| 69.7 | unstated | stage69_ml_assembly (lean); stage69_ml_assembly_small_step (lean); stage69_ml_assembly_value_increase (lean); stage69_ml_assembly_zero_grad (lean) |  | 1.00 | yes |
| 70.2 | constant, copy | stage70_policy_evaluation_invalid_probability (python); stage70_policy_evaluation_zero_gamma (python) |  | 0.18 | yes |
| 70.3 | unasked | stage70_policy_improvement (python); stage70_policy_improvement_dominated_old (python); stage70_policy_improvement_negative (python); stage70_policy_improvement_tie (python) |  | 1.00 | yes |
| 70.4 | constant, unstated | stage70_dp_optimization (python); stage70_dp_optimization_capacity_zero (python); stage70_dp_optimization_skip_heavy (python); stage70_dp_optimization_tie (python) |  | 1.00 | yes |
| 70.6 | constant | stage70_sequential_assembly_terminal (python) |  | 0.15 | yes |
| 71.1 | unstated | verified_goal_71_1 (lean) | D-28 | 1.00 | yes |
| 71.6 | unstated | verified_goal_71_6 (lean) | D-28 | 1.00 | yes |
| 72.1 | unstated | verified_goal_72_1 (lean) |  | 1.00 | yes |
| 72.3 | unstated | verified_goal_72_3 (lean) |  | 1.00 | yes |
| 72.4 | unstated | verified_goal_72_4 (lean) | D-15 | 1.00 | yes |
| 72.5 | unstated | verified_goal_72_5 (lean) |  | 1.00 | yes |
| 72.6 | unstated | verified_goal_72_6 (lean) |  | 1.00 | yes |
| 72.7 | unstated | verified_goal_72_7 (lean) |  | 1.00 | yes |
| 72.9 | unstated | verified_goal_72_9 (lean) | D-11 | 1.00 | yes |
| 72.10 | unstated | verified_goal_72_10 (lean) | D-9 | 1.00 | yes |
| 73.1 | unstated | verified_goal_73_1 (lean) | D-15 | 1.00 | yes |
| 73.2 | unstated | verified_goal_73_2 (lean) |  | 1.00 | yes |
| 73.3 | unstated | verified_goal_73_3 (lean) |  | 1.00 | yes |
| 73.4 | unstated | verified_goal_73_4 (lean) | D-15 | 1.00 | yes |
| 73.5 | unstated | verified_goal_73_5 (lean) | D-15 D-21 | 1.00 | yes |
| 73.6 | unstated | verified_goal_73_6 (lean) |  | 1.00 | yes |
| 73.7 | unstated | verified_goal_73_7 (lean) |  | 1.00 | yes |
| 73.8 | unstated | verified_goal_73_8 (lean) |  | 1.00 | yes |
| 73.11 | unasked | verified_goal_sibling_73_11 (lean) |  | 1.00 | yes |
| 74.1 | unstated | verified_goal_74_1 (python) |  | 1.00 | yes |
| 74.2 | unstated | verified_goal_74_2 (python) |  | 1.00 | yes |
| 74.3 | unstated | verified_goal_74_3 (python) |  | 1.00 | yes |
| 74.4 | unstated | verified_goal_74_4 (python) |  | 1.00 | yes |
| 74.5 | unstated | verified_goal_74_5 (python) | D-42 | 1.00 | yes |
| 74.6 | unstated | verified_goal_74_6 (python) |  | 1.00 | yes |
| 74.7 | unstated | verified_goal_74_7 (python) |  | 1.00 | yes |
| 74.8 | unstated | verified_goal_74_8 (python) |  | 1.00 | yes |
| 74.9 | unstated | verified_goal_74_9 (python) | D-16 | 1.00 | yes |
| 74.10 | unstated | verified_goal_74_10 (python) |  | 1.00 | yes |
| 75.1 | unstated | verified_goal_75_1 (lean) |  | 1.00 | yes |
| 75.2 | unstated | verified_goal_75_2 (lean) | D-13 D-14 | 1.00 | yes |
| 75.3 | unstated | verified_goal_75_3 (lean) |  | 1.00 | yes |
| 75.4 | unstated | verified_goal_75_4 (lean) | D-16 | 1.00 | yes |
| 75.5 | unstated | verified_goal_75_5 (lean) |  | 1.00 | yes |
| 75.6 | unstated | verified_goal_75_6 (lean) |  | 1.00 | yes |
| 75.7 | mismatch | verified_goal_75_7 (lean) |  | 1.00 | yes |
| 75.8 | unstated | verified_goal_75_8 (lean) |  | 1.00 | yes |
| 75.12 | unasked | verified_goal_sibling_75_12 (lean) |  | 1.00 | yes |
| 76.1 | unstated | verified_goal_76_1 (lean) | D-15 | 1.00 | yes |
| 76.2 | unstated | verified_goal_76_2 (lean) |  | 1.00 | yes |
| 76.3 | unstated | verified_goal_76_3 (lean) |  | 1.00 | yes |
| 76.4 | unstated | verified_goal_76_4 (lean) |  | 1.00 | yes |
| 76.5 | unstated | verified_goal_76_5 (lean) |  | 1.00 | yes |
| 76.6 | unstated | verified_goal_76_6 (lean) |  | 1.00 | yes |
| 76.7 | unstated | verified_goal_76_7 (lean) |  | 1.00 | yes |
| 76.8 | unstated | verified_goal_76_8 (lean) |  | 1.00 | yes |
| 76.10 | copy | verified_goal_sibling_76_10 (lean) |  | 1.00 | yes |
| 76.12 | unstated | verified_goal_sibling_76_12 (lean) |  | 1.00 | yes |
| 77.2 | unstated | verified_goal_77_2 (python) |  | 1.00 | yes |
| 77.3 | unstated | verified_goal_77_3 (python) |  | 1.00 | yes |
| 77.4 | unstated | verified_goal_77_4 (lean) |  | 1.00 | yes |
| 77.5 | unstated | verified_goal_77_5 (python) | D-15 | 1.00 | yes |
| 77.6 | unstated | verified_goal_77_6 (python) | D-15 | 1.00 | yes |
| 77.7 | unstated | verified_goal_77_7 (lean) | D-15 | 1.00 | yes |
| 77.8 | unstated | verified_goal_77_8 (python) | D-15 | 1.00 | yes |
| 77.13 | unstated | verified_goal_sibling_77_13 (python) |  | 1.00 | yes |
| 77.15 | mismatch | verified_goal_sibling_77_15 (python) | D-37 | 1.00 | yes |
| 78.1 | unstated | verified_goal_78_1 (lean) | D-15 | 1.00 | yes |
| 78.2 | unstated | verified_goal_78_2 (python) | D-9 D-11 | 1.00 | yes |
| 78.3 | unstated | verified_goal_78_3 (python) | D-15 | 1.00 | yes |
| 78.4 | unstated | verified_goal_78_4 (python) |  | 1.00 | yes |
| 78.5 | unstated | verified_goal_78_5 (python) |  | 1.00 | yes |
| 78.6 | unstated | verified_goal_78_6 (python) |  | 1.00 | yes |
| 78.7 | unstated | verified_goal_78_7 (python) |  | 1.00 | yes |
| 78.8 | unstated | verified_goal_78_8 (python) | D-16 | 1.00 | yes |
| 78.9 | unstated | verified_goal_78_9 (python) | D-9 D-15 | 1.00 | yes |
| 78.12 | constant | verified_goal_sibling_78_12 (python) |  | 1.00 | no (no schedule trains it) |
| 78.18 | constant | verified_goal_sibling_78_18 (python) |  | 1.00 | yes |
| 78.19 | constant | verified_goal_sibling_78_19 (python) |  | 1.00 | yes |
| 79.1 | unstated | verified_goal_79_1 (python) |  | 1.00 | yes |
| 79.2 | unstated | verified_goal_79_2 (python) | D-15 | 1.00 | yes |
| 79.3 | unstated | verified_goal_79_3 (python) | D-16 | 1.00 | yes |
| 79.4 | unstated | verified_goal_79_4 (python) | D-15 | 1.00 | yes |
| 79.5 | unstated | verified_goal_79_5 (python) |  | 1.00 | yes |
| 79.6 | unstated | verified_goal_79_6 (python) | D-15 | 1.00 | yes |
| 79.7 | unstated | verified_goal_79_7 (python) |  | 1.00 | yes |
| 79.8 | unstated | verified_goal_79_8 (python) |  | 1.00 | yes |
| 79.9 | mismatch | verified_goal_sibling_79_9 (python) | D-37 | 1.00 | yes |
| 79.16 | mismatch | verified_goal_sibling_79_16 (python) | D-37 | 1.00 | yes |
| 80.1 | unstated | verified_goal_80_1 (lean) | D-15 | 1.00 | yes |
| 80.2 | unstated | verified_goal_80_2 (lean) | D-15 | 1.00 | yes |
| 80.3 | unstated | verified_goal_80_3 (lean) | D-15 | 1.00 | yes |
| 80.4 | unstated | verified_goal_80_4 (lean) |  | 1.00 | yes |
| 80.5 | unstated | verified_goal_80_5 (lean) |  | 1.00 | yes |
| 80.6 | unstated | verified_goal_80_6 (lean) | D-21 | 1.00 | yes |
| 80.7 | unstated | verified_goal_80_7 (lean) | D-15 | 1.00 | yes |
| 80.8 | unstated | verified_goal_80_8 (lean) | D-9 D-15 | 1.00 | yes |
| 81.1 | unstated | verified_goal_81_1 (lean) | D-16 | 1.00 | yes |
| 81.2 | unstated | verified_goal_81_2 (lean) |  | 1.00 | yes |
| 81.3 | unstated | verified_goal_81_3 (lean) | D-16 | 1.00 | yes |
| 81.4 | unstated | verified_goal_81_4 (lean) | D-15 D-16 | 1.00 | yes |
| 81.5 | unstated | verified_goal_81_5 (lean) | D-16 | 1.00 | yes |
| 81.6 | unstated | verified_goal_81_6 (lean) |  | 1.00 | yes |
| 81.7 | unstated | verified_goal_81_7 (lean) |  | 1.00 | yes |
| 81.8 | unstated | verified_goal_81_8 (lean) |  | 1.00 | yes |
| 82.1 | unstated | verified_goal_82_1 (lean) | D-16 | 1.00 | yes |
| 82.2 | unstated | verified_goal_82_2 (lean) | D-16 | 1.00 | yes |
| 82.3 | unstated | verified_goal_82_3 (lean) | D-15 | 1.00 | yes |
| 82.4 | unstated | verified_goal_82_4 (lean) | D-16 | 1.00 | yes |
| 82.5 | unstated | verified_goal_82_5 (lean) | D-16 | 1.00 | yes |
| 82.6 | unstated | verified_goal_82_6 (lean) |  | 1.00 | yes |
| 82.7 | unstated | verified_goal_82_7 (lean) | D-16 | 1.00 | yes |
| 82.8 | unstated | verified_goal_82_8 (lean) | D-16 | 1.00 | yes |
| 83.1 | unstated | verified_goal_83_1 (lean) | D-16 | 1.00 | yes |
| 83.2 | unstated | verified_goal_83_2 (lean) | D-16 | 1.00 | yes |
| 83.3 | unstated | verified_goal_83_3 (lean) |  | 1.00 | yes |
| 83.4 | unstated | verified_goal_83_4 (lean) |  | 1.00 | yes |
| 83.5 | unstated | verified_goal_83_5 (lean) |  | 1.00 | yes |
| 83.6 | unstated | verified_goal_83_6 (lean) | D-15 | 1.00 | yes |
| 83.7 | unstated | verified_goal_83_7 (lean) |  | 1.00 | yes |
| 83.8 | unstated | verified_goal_83_8 (lean) | D-9 | 1.00 | yes |
| 83.9 | unstated | verified_goal_sibling_83_9 (lean) |  | 1.00 | yes |
| 83.10 | unasked | verified_goal_sibling_83_10 (lean) |  | 1.00 | yes |
| 83.11 | unasked | verified_goal_sibling_83_11 (lean) |  | 1.00 | yes |
| 83.13 | unasked | verified_goal_sibling_83_13 (lean) |  | 1.00 | yes |
| 83.14 | mismatch | verified_goal_sibling_83_14 (lean) |  | 1.00 | yes |
| 83.16 | unasked | verified_goal_sibling_83_16 (lean) |  | 1.00 | yes |
| 84.1 | unstated | verified_goal_84_1 (lean) |  | 1.00 | yes |
| 84.2 | unstated | verified_goal_84_2 (lean) | D-16 | 1.00 | yes |
| 84.3 | unstated | verified_goal_84_3 (lean) | D-9 D-16 | 1.00 | yes |
| 84.4 | unstated | verified_goal_84_4 (lean) |  | 1.00 | yes |
| 84.5 | unstated | verified_goal_84_5 (lean) |  | 1.00 | yes |
| 84.6 | unstated | verified_goal_84_6 (lean) |  | 1.00 | yes |
| 84.7 | unstated | verified_goal_84_7 (lean) |  | 1.00 | yes |
| 84.8 | unstated | verified_goal_84_8 (lean) | D-16 | 1.00 | yes |
| 84.9 | unstated | verified_goal_84_9 (lean) | D-9 D-16 D-21 | 1.00 | yes |
| 84.10 | unstated | verified_goal_84_10 (lean) |  | 1.00 | yes |
| 84.14 | mismatch | verified_goal_sibling_84_14 (lean) |  | 1.00 | yes |
<!-- END breaks -->

## 5. Lane-local reasons per stage

Stages whose none rows are all lane-local. They train in Phase A.

<!-- BEGIN local -->
| stage | classes | lanes (tool) |
|---|---|---|
| 2.17 | cap | add_multiply (python), three_operations (python), multiply_add (python) |
| 2.17.1 | cap | add_multiply (python), multiply_add (python) |
| 2.17.2 | cap | multiply_add (python), add_multiply (python), div_add (python), add_div (python) |
| 2.17.3 | cap | parentheses (python) |
| 2.17.4 | cap | multiply_add (python), three_operations (python), div_add (python), add_div (python), add_multiply (python) |
| 2.17.5 | cap | multiply_add (python), parentheses (python), div_add (python), add_div (python), add_multiply (python), three_operations (python) |
| 2.18 | cap | add_multiply (python), three_operations (python), multiply_add (python) |
| 2.18.1 | cap | add_multiply (python), multiply_add (python) |
| 2.18.2 | cap | add_multiply (python), multiply_add (python) |
| 2.18.3 | cap | add_multiply (python), three_operations (python), multiply_add (python) |
| 2.19 | cap | add_multiply (python), three_operations (python), multiply_add (python) |
| 2.30.1 | cap | negative_addsub_6_7digit (python) |
| 2.30.2 | cap | negative_mul_6digit (python) |
| 2.30.3 | cap | negative_div_6_7digit (python) |
| 2.30.4 | cap | negative_mixed_ops_6_7digit (python) |
| 2.31 | cap | pemdas_negative_3_4digit (python) |
| 2.32 | cap | pemdas_negative_5_6digit (python) |
| 6.9.1 | tool_structure | power_of_power (python), product_rule (python), quotient_rule (python) |
| 6.9.2 | tool_structure | power_of_power (python), product_rule (python), quotient_rule (python) |
| 6.9.3 | tool_structure | power_of_power (python), product_rule (python), quotient_rule (python) |
| 6.9.4 | tool_structure | power_of_power (python), product_rule (python), quotient_rule (python) |
| 6.22.2 | comparator | measurement_add_boundary (python), measurement_add_sub (python), measurement_mul_boundary (python), measurement_sub_decimal (python), measurement_mul_div (python), measurement_div_boundary (python) |
| 14.1 | not_built | zero_reveals_constant (lean), positive_domain_legality (lean), integer_codomain_check (lean) |
| 14.2 | not_built | shift_difference_telescopes (lean), backward_shift_legality (lean), two_anchor_linear_value (lean) |
| 14.4 | branch, claim_echo, not_built | additive_integer_value (lean), zero_from_additivity (lean), odd_function_negation (lean) |
| 14.6 | not_built | compose_two_tables (lean), iterate_finite_table (lean), fixed_point_orbit (lean), inverse_table_lookup (lean) |
| 15.12 | tool_structure | formula (none), edge (none), small_oracle (none), witness (none) |
| 15.15 | tool_structure | formula (none), edge (none), small_oracle (none), witness (none) |
| 16.12 | branch | n_equals_one (lean) |
| 23.4 | branch | n_equals_one (lean) |
| 23.14 | tool_structure | square_multiplier (python) |
| 25.2 | tool_structure | core (lean) |
| 25.4 | lean_cannot | core (lean) |
| 31.1 | tool_structure | finite_sample_space_probability (none) |
| 31.6 | not_built | expectation_indicator_sum (none) |
| 31.10 | tool_structure | descriptive_statistics (none) |
| 31.15 | tool_structure | probability_stats_proof_assembly (none) |
| 32.4 | tool_label | stage32_matrix_multiplication_edge (python) |
| 34.1 | not_built | truth_table_evaluation (python) |
| 34.2 | not_built | de_morgan_nnf (python) |
| 34.4 | not_built | cnf_conversion (python) |
| 34.5 | not_built | dnf_conversion (python) |
| 34.6 | not_built | logic_classification (python) |
| 34.7 | not_built | boolean_simplification (python) |
| 34.9 | not_built | quantifier_negation (python) |
| 34.10 | not_built | circuit_equivalence (python) |
| 34.11 | not_built | sat_unsat (python) |
| 34.12 | not_built | logic_proof_assembly (python) |
| 34.18 | reader | induction_structural_tree (lean) |
| 35.2 | not_built | cartesian_relations (none) |
| 35.4 | not_built | map_classification (none) |
| 35.5 | not_built | composition_inverse (none) |
| 35.6 | not_built | equivalence_relations (none) |
| 35.7 | not_built | partitions (none) |
| 35.9 | not_built | hasse_diagram_lite (none) |
| 35.10 | not_built | closure_operations (none) |
| 35.12 | tool_structure | finite_automata_lite (none) |
| 35.13 | not_built | discrete_structures_proof_assembly (none) |
| 36.5 | not_built | stage36_tangent_line (lean), stage36_tangent_line_edge (lean) |
| 36.6 | not_built | stage36_monotonicity (lean), stage36_monotonicity_edge (lean) |
| 38.1 | not_built | abstract_group_38_1 (python), abstract_group_38_1_edge (python) |
| 38.2 | not_built | abstract_group_38_2 (python), abstract_group_38_2_edge (python) |
| 38.4 | not_built | abstract_group_38_4 (python), abstract_group_38_4_edge (python) |
| 38.5 | not_built | abstract_group_38_5 (python), abstract_group_38_5_edge (python) |
| 38.6 | not_built | abstract_group_38_6 (python), abstract_group_38_6_edge (python) |
| 38.7 | not_built | abstract_group_38_7 (python), abstract_group_38_7_edge (python) |
| 38.8 | not_built | abstract_group_38_8 (python), abstract_group_38_8_edge (python) |
| 38.10 | not_built | abstract_group_38_10 (python), abstract_group_38_10_edge (python) |
| 38.11 | not_built | abstract_group_38_11 (python), abstract_group_38_11_edge (python) |
| 38.12 | not_built | abstract_group_38_12 (python), abstract_group_38_12_edge (python) |
| 38.14 | not_built | abstract_group_38_14 (python), abstract_group_38_14_edge (python) |
| 38.16 | not_built | abstract_group_38_16 (python), abstract_group_38_16_edge (python) |
| 38.18 | not_built | abstract_group_38_18 (python), abstract_group_38_18_edge (python) |
| 39.2 | claim_echo | abstract_ring_39_2 (lean), abstract_ring_39_2_edge (lean) |
| 52.2 | reader | rounded_closure_52_2 (lean) |
| 55.2 | reader | rounded_closure_55_2 (lean) |
| 55.3 | reader | rounded_closure_55_3 (lean) |
| 55.5.4 | reader | rounded_closure_55_5_4 (lean) |
| 55.6 | reader | rounded_closure_55_6 (lean) |
| 58.2 | duplicate_row | verified_goal_58_2 (lean) |
| 58.2.1 | duplicate_row | verified_goal_58_2_1 (lean) |
| 58.2.2 | duplicate_row | verified_goal_58_2_2 (lean) |
| 58.2.3 | duplicate_row | verified_goal_58_2_3 (lean) |
| 58.6 | duplicate_row | verified_goal_58_6 (lean) |
| 58.7 | duplicate_row | verified_goal_58_7 (lean) |
| 59.2 | duplicate_row | verified_goal_59_2 (lean) |
| 59.6 | duplicate_row | verified_goal_59_6 (lean) |
| 60.1 | reader | verified_goal_60_1 (lean) |
| 60.2 | reader | verified_goal_60_2 (lean) |
| 60.2.3 | reader | verified_goal_60_2_3 (lean) |
| 60.2.4 | reader | verified_goal_60_2_4 (lean) |
| 60.5 | reader | verified_goal_60_5_proof_assembly (lean) |
| 60.6 | reader | verified_goal_60_6 (lean) |
| 60.7 | reader | verified_goal_60_7 (lean) |
| 61.2 | duplicate_row | verified_goal_61_2 (lean) |
| 61.7 | duplicate_row | verified_goal_61_7 (lean) |
| 62.4 | duplicate_row | verified_goal_62_4_proof_assembly (lean) |
| 62.6 | duplicate_row | verified_goal_62_6_proof_assembly (lean) |
| 62.7 | reader | verified_goal_62_7_proof_assembly (lean) |
| 64.7 | other | antipodal_not_unique (python) |
| 64.8 | other | upper_half_plane_boundary (python) |
| 64.12 | other | parallel_affine (python) |
| 66.1 | branch | segment_off_line (lean) |
| 72.2 | other | verified_goal_72_2 (lean) |
| 72.8 | other | verified_goal_72_8 (lean) |
| 72.11 | tool_structure | verified_goal_sibling_72_11 (lean) |
| 72.13 | reader | verified_goal_sibling_72_13 (lean) |
| 72.14 | reader | verified_goal_sibling_72_14 (lean) |
| 73.9 | reader | verified_goal_sibling_73_9 (lean) |
| 73.12 | reader | verified_goal_sibling_73_12 (lean) |
| 73.13 | reader | verified_goal_sibling_73_13 (lean) |
| 73.15 | reader | verified_goal_sibling_73_15 (lean) |
| 73.16 | reader | verified_goal_sibling_73_16 (lean) |
| 75.9 | reader | verified_goal_sibling_75_9 (lean) |
| 75.10 | reader | verified_goal_sibling_75_10 (lean) |
| 75.11 | reader | verified_goal_sibling_75_11 (lean) |
| 75.13 | reader | verified_goal_sibling_75_13 (lean) |
| 75.14 | reader | verified_goal_sibling_75_14 (lean) |
| 75.15 | reader | verified_goal_sibling_75_15 (lean) |
| 75.16 | reader | verified_goal_sibling_75_16 (lean) |
| 77.1 | tool_structure | verified_goal_77_1 (python) |
| 77.10 | tool_label | verified_goal_sibling_77_10 (python) |
| 80.12 | reader | verified_goal_sibling_80_12 (lean) |
| 80.13 | reader | verified_goal_sibling_80_13 (lean) |
| 80.14 | reader | verified_goal_sibling_80_14 (lean) |
| 81.10 | reader | verified_goal_sibling_81_10 (lean) |
| 81.11 | reader | verified_goal_sibling_81_11 (lean) |
| 81.12 | other | verified_goal_sibling_81_12 (lean) |
| 81.13 | reader | verified_goal_sibling_81_13 (lean) |
| 81.14 | reader | verified_goal_sibling_81_14 (lean) |
| 81.15 | reader | verified_goal_sibling_81_15 (lean) |
| 82.12 | other | verified_goal_sibling_82_12 (lean) |
| 82.13 | tool_structure | verified_goal_sibling_82_13 (lean) |
| 82.16 | tool_structure | verified_goal_sibling_82_16 (lean) |
| 84.12 | other | verified_goal_sibling_84_12 (lean) |
| 84.18 | other | verified_goal_sibling_84_18 (lean) |
| 84.19 | lean_cannot | verified_goal_sibling_84_19 (lean) |
<!-- END local -->

## 6. Duplicate stages

Over every real stage of bands 2-84 (old and sibling), seeds 1-400, the training path. Two counts per pair (A, B) at the same seed: the byte-identical question (`same q`, and of those with the same answer and trace body), and the same instance in other words (no byte match, but the same numbers in the question, the same answer and the same trace body). A pair where every draw of A is covered is a duplicate; mutual covers form a group, the first member in schedule order is kept, and the others are held as `duplicate of <kept>`. Only trained stages are held.

<!-- BEGIN duplicates -->
| group | kind | kept | held | counts (seeds 1-400) |
|---|---|---|---|---|
| 16.11 = 23.1 | byte-identical | 16.11 | 23.1 | 23.1~16.11: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 16.12 = 23.4 | byte-identical | 16.12 | 23.4 | 23.4~16.12: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 16.13 = 23.5 | byte-identical | 16.13 | 23.5 | 23.5~16.13: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 16.14 = 23.9 | byte-identical | 16.14 | 23.9 | 23.9~16.14: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 16.16 = 23.11 | byte-identical | 16.16 | 23.11 | 23.11~16.16: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 16.17 = 23.6 | byte-identical | 16.17 | 23.6 | 23.6~16.17: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 34.2 = 34.4 = 34.5 = 34.10 | other words | 34.2 | 34.4, 34.5, 34.10 | 34.4~34.2: same q 0/400, same q+answer+trace 0/400, other words 400/400; 34.5~34.2: same q 0/400, same q+answer+trace 0/400, other words 400/400; 34.10~34.2: same q 0/400, same q+answer+trace 0/400, other words 400/400 |
| 38.7 = 40.2 | other words | 38.7 | 40.2 | 40.2~38.7: same q 183/400, same q+answer+trace 183/400, other words 217/400 |
| 38.10 = 38.11 | other words | 38.10 | 38.11 | 38.11~38.10: same q 0/400, same q+answer+trace 0/400, other words 400/400 |
| 38.14 = 40.3 | other words | 38.14 | 40.3 | 40.3~38.14: same q 298/400, same q+answer+trace 298/400, other words 102/400 |
| 38.16 = 40.5 | other words | 38.16 | 40.5 | 40.5~38.16: same q 195/400, same q+answer+trace 195/400, other words 205/400 |
| 38.17 = 40.6 | other words | 38.17 | 40.6 | 40.6~38.17: same q 298/400, same q+answer+trace 298/400, other words 102/400 |
| 39.8 = 40.8 | other words | 39.8 | 40.8 | 40.8~39.8: same q 198/400, same q+answer+trace 198/400, other words 202/400 |
| 39.9 = 40.9 | other words | 39.9 | 40.9 | 40.9~39.9: same q 200/400, same q+answer+trace 200/400, other words 200/400 |
| 58.1 = 58.2.1 = 58.6 | byte-identical | 58.1 | 58.2.1, 58.6 | 58.2.1~58.1: same q 400/400, same q+answer+trace 400/400, other words 0/400; 58.6~58.1: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 58.2.2 = 58.3 | byte-identical | 58.2.2 | 58.3 | 58.3~58.2.2: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 58.2.3 = 58.2.4 = 58.7 | byte-identical | 58.2.3 | 58.2.4, 58.7 | 58.2.4~58.2.3: same q 400/400, same q+answer+trace 400/400, other words 0/400; 58.7~58.2.3: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 59.2.1 = 59.6 | byte-identical | 59.2.1 | 59.6 | 59.6~59.2.1: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 60.1 = 60.2.4 = 60.6 = 60.7 | byte-identical | 60.1 | 60.2.4, 60.6, 60.7 | 60.2.4~60.1: same q 400/400, same q+answer+trace 400/400, other words 0/400; 60.6~60.1: same q 400/400, same q+answer+trace 400/400, other words 0/400; 60.7~60.1: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 61.1 = 61.7 | byte-identical | 61.1 | 61.7 | 61.7~61.1: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
| 61.6 = 62.4 | other words | 61.6 | 62.4 | 62.4~61.6: same q 0/400, same q+answer+trace 0/400, other words 400/400 |
| 62.5 = 62.6 | byte-identical | 62.5 | 62.6 | 62.6~62.5: same q 400/400, same q+answer+trace 400/400, other words 0/400 |
<!-- END duplicates -->

### Partial overlaps (not held)

Pairs with any overlap that is not a full cover.

<!-- BEGIN partial -->
| A | B | draws A, B | same question, same seed | same q, answer and trace | same instance, other words |
|---|---|---|---|---|---|
| 2.6 | 2.14 | 400, 800 | 79 | 29 | 0 |
| 2.7 | 2.14 | 400, 800 | 19 | 19 | 51 |
| 2.10.1 | 2.10.2 | 400, 400 | 18 | 18 | 0 |
| 2.10.1 | 2.10.3 | 400, 400 | 18 | 18 | 0 |
| 2.10.2 | 2.10.3 | 400, 400 | 85 | 85 | 0 |
| 2.11.1 | 2.11.2 | 400, 400 | 32 | 32 | 0 |
| 2.11.1 | 2.11.3 | 400, 400 | 32 | 32 | 0 |
| 2.11.2 | 2.11.3 | 400, 400 | 110 | 110 | 0 |
| 2.12.1 | 2.12.2 | 400, 400 | 18 | 18 | 0 |
| 2.12.1 | 2.12.3 | 400, 400 | 18 | 18 | 0 |
| 2.12.1 | 2.12.4 | 400, 400 | 15 | 15 | 0 |
| 2.12.2 | 2.12.3 | 400, 400 | 85 | 85 | 0 |
| 2.12.2 | 2.12.4 | 400, 400 | 34 | 34 | 0 |
| 2.12.3 | 2.12.4 | 400, 400 | 34 | 34 | 0 |
| 2.16.1 | 2.16.2 | 400, 400 | 1 | 1 | 0 |
| 2.16.2 | 2.16.3 | 400, 400 | 5 | 5 | 0 |
| 2.17.2 | 2.17.3 | 400, 400 | 353 | 353 | 0 |
| 2.17.2 | 2.17.4 | 400, 400 | 10 | 10 | 0 |
| 2.17.3 | 2.17.4 | 400, 400 | 10 | 10 | 0 |
| 2.29.1 | 2.29.3 | 400, 400 | 109 | 109 | 0 |
| 2.30.1 | 2.30.4 | 400, 400 | 109 | 109 | 0 |
| 3.7.2 | 3.8 | 400, 400 | 1 | 1 | 0 |
| 3.10.2 | 3.10.3 | 400, 400 | 2 | 2 | 0 |
| 3.13.1 | 3.13.2 | 400, 400 | 26 | 26 | 0 |
| 3.13.3 | 3.13.4 | 400, 400 | 72 | 72 | 72 |
| 4.4.2 | 4.5.2 | 400, 400 | 2 | 2 | 0 |
| 4.5.5 | 4.7.4 | 400, 400 | 53 | 53 | 0 |
| 4.9.1 | 4.9.2 | 400, 400 | 156 | 156 | 0 |
| 5.1.3 | 5.1.4 | 400, 400 | 14 | 14 | 0 |
| 5.2.4 | 5.3.2 | 400, 400 | 7 | 0 | 0 |
| 6.2.1 | 6.2.2 | 1200, 1200 | 236 | 236 | 0 |
| 6.2.1 | 6.2.3 | 1200, 1200 | 290 | 290 | 0 |
| 6.2.1 | 6.2.4 | 1200, 1200 | 228 | 228 | 0 |
| 6.2.1 | 6.2.5 | 1200, 1200 | 191 | 191 | 0 |
| 6.2.2 | 6.2.3 | 1200, 1200 | 195 | 195 | 0 |
| 6.2.2 | 6.2.4 | 1200, 1200 | 405 | 405 | 0 |
| 6.2.2 | 6.2.5 | 1200, 1200 | 191 | 191 | 0 |
| 6.2.3 | 6.2.4 | 1200, 1200 | 195 | 195 | 0 |
| 6.2.3 | 6.2.5 | 1200, 1200 | 191 | 191 | 0 |
| 6.2.4 | 6.2.5 | 1200, 1200 | 191 | 191 | 0 |
| 6.3.1 | 6.3.2 | 1200, 1200 | 610 | 610 | 0 |
| 6.3.1 | 6.3.3 | 1200, 1200 | 309 | 309 | 0 |
| 6.3.1 | 6.3.4 | 1200, 1200 | 519 | 188 | 0 |
| 6.3.1 | 6.3.5 | 1200, 1200 | 271 | 271 | 0 |
| 6.3.1 | 6.3.6 | 1200, 1200 | 303 | 303 | 0 |
| 6.3.2 | 6.3.3 | 1200, 1200 | 340 | 340 | 0 |
| 6.3.2 | 6.3.4 | 1200, 1200 | 517 | 188 | 0 |
| 6.3.2 | 6.3.5 | 1200, 1200 | 299 | 299 | 0 |
| 6.3.2 | 6.3.6 | 1200, 1200 | 337 | 337 | 0 |
| 6.3.3 | 6.3.4 | 1200, 1200 | 295 | 0 | 0 |
| 6.3.3 | 6.3.5 | 1200, 1200 | 516 | 516 | 0 |
| 6.3.3 | 6.3.6 | 1200, 1200 | 722 | 722 | 0 |
| 6.3.4 | 6.3.5 | 1200, 1200 | 263 | 0 | 0 |
| 6.3.4 | 6.3.6 | 1200, 1200 | 293 | 0 | 0 |
| 6.3.5 | 6.3.6 | 1200, 1200 | 548 | 548 | 0 |
| 6.9.1 | 6.9.2 | 1200, 1200 | 704 | 704 | 0 |
| 6.9.1 | 6.9.3 | 1200, 1200 | 137 | 137 | 0 |
| 6.9.1 | 6.9.4 | 1200, 1200 | 4 | 4 | 0 |
| 6.9.2 | 6.9.3 | 1200, 1200 | 188 | 188 | 0 |
| 6.9.2 | 6.9.4 | 1200, 1200 | 4 | 4 | 0 |
| 6.9.3 | 6.9.4 | 1200, 1200 | 8 | 8 | 0 |
| 6.10.1 | 6.10.2 | 1200, 1200 | 800 | 800 | 0 |
| 6.10.1 | 6.10.3 | 1200, 1200 | 288 | 288 | 0 |
| 6.10.2 | 6.10.3 | 1200, 1200 | 288 | 288 | 0 |
| 16.10 | 23.2 | 400, 400 | 26 | 26 | 1 |
| 18.11 | 18.12 | 400, 400 | 0 | 0 | 143 |
| 19.14 | 28.4 | 400, 400 | 77 | 0 | 0 |
| 25.8 | 25.9 | 400, 400 | 29 | 0 | 0 |
| 25.12 | 26.12 | 400, 400 | 2 | 0 | 0 |
| 25.13 | 26.9 | 400, 400 | 0 | 0 | 62 |
| 38.2 | 38.3 | 400, 400 | 173 | 173 | 62 |
| 38.2 | 38.4 | 400, 400 | 182 | 182 | 61 |
| 38.2 | 38.5 | 400, 400 | 2 | 2 | 1 |
| 38.3 | 38.4 | 400, 400 | 153 | 153 | 52 |
| 38.3 | 38.5 | 400, 400 | 3 | 3 | 1 |
| 38.4 | 38.5 | 400, 400 | 2 | 2 | 1 |
| 38.5 | 38.6 | 400, 400 | 255 | 255 | 0 |
| 38.9 | 40.1 | 400, 400 | 168 | 0 | 0 |
| 38.13 | 40.4 | 400, 400 | 179 | 0 | 0 |
| 59.2.1 | 59.2.3 | 400, 400 | 64 | 64 | 5 |
| 59.2.3 | 59.6 | 400, 400 | 64 | 64 | 5 |
| 59.3 | 59.7 | 400, 400 | 0 | 0 | 1 |
| 71.4 | 71.6 | 400, 400 | 0 | 0 | 339 |
| 72.2 | 72.8 | 400, 400 | 0 | 0 | 192 |
| 72.4 | 72.14 | 400, 400 | 0 | 0 | 92 |
| 72.9 | 72.19 | 400, 400 | 0 | 0 | 121 |
| 73.2 | 73.10 | 400, 400 | 0 | 0 | 38 |
| 75.6 | 75.14 | 400, 400 | 0 | 0 | 209 |
| 81.3 | 81.11 | 400, 400 | 0 | 0 | 76 |
<!-- END partial -->

### Conflicts: one question, two targets

Pairs of trained stages where a question one draws, at any seed, is a question the other draws too (byte-identical, or the same unspun template so that the spin alone differs), and the other's target for it (answer and trace body) is not the same. Any phase that mixes the two stages trains two targets for one question, so this is a contract break across stages that no single-stage test sees. Every connected part was read by hand (both DSL texts drawn and diffed, `ignored/spec03/w-none/logs2/conflict_traces.txt`). The stage whose trace differs from the others is held; where the reading cannot say which one is wrong, every member of the part is held and the table says "unclear". A part with no reading, or one a new edge changed, makes `ledger` refuse.

<!-- BEGIN conflicts -->
| A | B | A's draws with another target in B | B's draws with another target in A | held | example |
|---|---|---|---|---|---|
| 2.6 | 2.14 | 50/400 (0 another answer) | 50/800 (0 another answer) | 2.6 | byte-identical, seed 303: Calculate $345 + 858$? -> 1,203 / 1,203 (same answer, another trace) |
| 4.4.6 | 4.11.2 | 3/400 (0 another answer) | 3/400 (0 another answer) | 4.11.2 | byte-identical, seed 181: Figure out $2.8 / 1.4$? -> 2 / 2 (same answer, another trace) |
| 5.2.1 | 5.3.1 | 9/400 (0 another answer) | 4/400 (0 another answer) | 5.3.1 | spin only, seed 158: {{SOLVE_QUERY}} $x + 1 = 11$? -> 10 / 10 (same answer, another trace) |
| 5.2.2 | 5.3.2 | 2/400 (0 another answer) | 2/400 (0 another answer) | 5.3.2 | spin only, seed 165: {{SOLVE_QUERY}} $x + 10 = −99,989$? -> −99,999 / −99,999 (same answer, another trace) |
| 5.2.3 | 5.3.1 | 30/400 (0 another answer) | 25/400 (0 another answer) | 5.3.1 | byte-identical, seed 323: Find all solutions to $2x = −20$? -> −10 / −10 (same answer, another trace) |
| 5.2.4 | 5.3.2 | 46/400 (0 another answer) | 32/400 (0 another answer) | 5.3.2 | byte-identical, seed 258: Determine the solution of $2x = 20,000$? -> 10,000 / 10,000 (same answer, another trace) |
| 6.3.1 | 6.3.4 | 420/1200 (0 another answer) | 359/1200 (0 another answer) | 6.3.4 | byte-identical, seed 20: Factor the minus-one-root polynomial $x^2 + 10x + 9$ -> (x + 1)(x + 9) / (x + 1)(x + 9) (same answer, another trace) |
| 6.3.2 | 6.3.4 | 440/1200 (0 another answer) | 389/1200 (0 another answer) | 6.3.4 | byte-identical, seed 131: Factor $x^2 + 12x + 36$. -> (x + 6)(x + 6) / (x + 6)(x + 6) (same answer, another trace) |
| 6.3.2 | 6.3.5 | 9/1200 (9 another answer) | 5/1200 (5 another answer) | 6.3.5 | byte-identical, seed 183: Factor $x^2 + 4x + 4$. -> (x + 2)(x + 2) / (x + 2)^2 |
| 6.3.3 | 6.3.4 | 368/1200 (0 another answer) | 381/1200 (0 another answer) | 6.3.4 | byte-identical, seed 286: Factor $x^2 + 6x − 16$. -> (x − 2)(x + 8) / (x − 2)(x + 8) (same answer, another trace) |
| 6.3.3 | 6.3.5 | 6/1200 (6 another answer) | 6/1200 (6 another answer) | 6.3.5 | byte-identical, seed 381: Factor $x^2 − 16x + 64$. -> (x − 8)(x − 8) / (x − 8)^2 |
| 6.3.4 | 6.3.5 | 370/1200 (2 another answer) | 328/1200 (2 another answer) | 6.3.4, 6.3.5 | byte-identical, seed 345: Factor the leading-grouping polynomial $12x^2 - 19x - 21$ -> (3x − 7)(4x + 3) / (3x − 7)(4x + 3) (same answer, another trace) |
| 6.3.4 | 6.3.6 | 373/1200 (0 another answer) | 360/1200 (0 another answer) | 6.3.4 | byte-identical, seed 345: Factor the leading-grouping polynomial $12x^2 - 19x - 21$ -> (3x − 7)(4x + 3) / (3x − 7)(4x + 3) (same answer, another trace) |
| 6.5.1 | 6.5.2 | 1/400 (0 another answer) | 1/400 (0 another answer) | 6.5.1, 6.5.2 | byte-identical, seed 387: Find all roots of $x^2 + 17x + 42 = 0$. -> x = −14, −3 / x = −14, −3 (same answer, another trace) |
| 6.5.1 | 6.5.3 | 23/400 (23 another answer) | 27/400 (27 another answer) | 6.5.1, 6.5.3 | byte-identical, seed 276: Determine the solution set for $x^2 + 10x + 25 = 0$. -> x = −5 / x = (−10 ± √0)/2 |
| 6.5.1 | 6.5.5 | 1/400 (1 another answer) | 1/400 (1 another answer) | 6.5.1, 6.5.5 | byte-identical, seed 353: Resolve the quadratic equation $x^2 − 36 = 0$. -> x = −6, 6 / x = (0 ± √144)/2 |
| 8.7 | 8.11 | 4/400 (0 another answer) | 2/400 (0 another answer) | 8.7, 8.11 | byte-identical, seed 11: Do Euclid parameters $m=10, n=4$ produce a primitive triple? -> not primitive / not primitive (same answer, another trace) |
| 16.8 | 16.15 | 29/400 (0 another answer) | 22/400 (0 another answer) | 16.8, 16.15 | byte-identical, seed 30: Represent 101 as a sum of two squares. -> (1, 10) / (1, 10) (same answer, another trace) |
| 19.14 | 28.4 | 90/400 (0 another answer) | 86/400 (0 another answer) | 19.14, 28.4 | byte-identical, seed 350: Check the proof-state handoff (x==0 mod 10, x==5 mod 15) before you recompute the checked CRT leaf. -> 20 mod 30 / 20 mod 30 (same answer, another trace) |
| 25.8 | 25.9 | 49/400 (0 another answer) | 159/400 (0 another answer) | 25.8, 25.9 | byte-identical, seed 86: Assemble the residue-table contradiction proving x^2!=2 mod 9 for every integer x. -> x^2!=2 mod 9 / x^2!=2 mod 9 (same answer, another trace) |
| 25.12 | 26.12 | 41/400 (41 another answer) | 18/400 (18 another answer) | 25.12, 26.12 | byte-identical, seed 15: For (a^2+b^2)/(ab+1)=k with (a,b)=(112,30), k=4: flip the root in a and land on a smaller pair. -> 8 / (30,8) with measure 142->38 |
| 38.9 | 40.1 | 189/400 (189 another answer) | 176/400 (176 another answer) | 38.9 | byte-identical, seed 381: Compute exactly. Is H a subgroup of the ambient group? Values: Z_10, H={0,3}. -> not_subgroup;\|H\|=2,n=10 / not_subgroup |
| 38.13 | 40.4 | 204/400 (204 another answer) | 179/400 (179 another answer) | 38.13 | byte-identical, seed 351: Compute exactly. Is the stated map f a homomorphism? Values: f:Z_10→Z_5, f=[0,1,2,3,0,4,1,2,3,4]. -> not_homomorphism;\|dom\|=10,\|cod\|=5 / not_homomorphism |

Each connected part, read by hand (`CONFLICT_READINGS`):

| part | held | which is wrong | what the two DSL texts show |
|---|---|---|---|
| 2.6, 2.14 | 2.6 | clear | 2.6's last line prints a sum of 1,000 or more with no thousands comma (`$= 1549$`) while its own answer and 2.14 print `1,549` (50 of 50 differing draws) |
| 4.4.6, 4.11.2 | 4.11.2 | clear | 4.11.2's restore line is false: `28 ÷ 14 = 2` and then `$= 20$`, `$dp:1 → 2$` (193 of the 193 division draws with a restore line, seeds 1-400); it also prints a sign line 4.4.6 does not. Re-read the pair after the fix |
| 5.2.1, 5.2.3, 5.3.1 | 5.3.1 | clear | the two-step stage draws a=1 or b=0 and prints degenerate lines (`$1x = 11 − 1$`, `$x = 10 ÷ 1$`, `$−20 + 0 = −20$`) the one-step stages do not |
| 5.2.2, 5.2.4, 5.3.2 | 5.3.2 | clear | as 5.3.1: a=1 or b=0 draws of the two-step stage print `1x` and `+ 0` lines |
| 6.3.1, 6.3.2, 6.3.3, 6.3.4, 6.3.5, 6.3.6 | 6.3.4, 6.3.5 | clear | 6.3.4 adds a split-middle line (`$x^2 + 9x + x + 9$`) the other five stages do not print; 6.3.5 answers a perfect square as `(x + 2)^2` where 6.3.2 and 6.3.3 answer `(x + 2)(x + 2)` (the majority form; the fix may instead move the majority to the square form) |
| 6.5.1, 6.5.2, 6.5.3, 6.5.5 | 6.5.1, 6.5.2, 6.5.3, 6.5.5 | unclear: all held | each stage solves by its own method (factor, ac split, discriminant, formula) and the question names none, so there is no majority; 6.5.3 and 6.5.5 also answer unsimplified (`x = (−10 ± √0)/2`). Holding 6.5.1 alone removes every edge |
| 8.7, 8.11 | 8.7, 8.11 | unclear: all held | two routes to `not primitive` (gcd of the triple against gcd(m, n) and parity); neither is wrong alone |
| 16.8, 16.15 | 16.8, 16.15 | unclear: all held | two trace grammars for one sum-of-two-squares question (`route: bounding` against `route: two_squares`) |
| 19.14, 28.4 | 19.14, 28.4 | unclear: all held | the question names both the proof-state handoff (19.14's goal) and the CRT leaf (28.4's goal); the traces differ in goal, route, lemma name and check |
| 25.8, 25.9 | 25.8, 25.9 | unclear: all held | one residue-table contradiction in two spellings (`assemble(contradiction) ⟵ residue_leaves` against `⊥ ← assemble({L_cases,L_qr})`) |
| 25.12, 26.12 | 25.12, 26.12 | unclear: all held | the answers differ: 25.12 gives the new root `8`, 26.12 the pair `(30,8)` with its measure; the child pair order differs too (`(8,30)` against `(30,8)`) |
| 38.9, 40.1 | 38.9 | clear | one question (`Is H a subgroup of the ambient group? Values: Z_10, H={0,3}.`): 40.1 answers the verdict only (`not_subgroup`, W-GFIX39, ruling 4) and 38.9 pads it (`not_subgroup;\|H\|=2,n=10`); band 38 is outside ruling 4's list |
| 38.13, 40.4 | 38.13 | clear | one question (`Is the stated map f a homomorphism? … f:Z_6→Z_3, f=[0,1,2,2,1,0]`): 40.4 answers the verdict only (`not_homomorphism`, W-GFIX39, ruling 4) and 38.13 still pads it (`not_homomorphism;\|dom\|=6,\|cod\|=3`); band 38 is outside ruling 4's list, and 38.13 is held for the padding (`unasked`) as well |
<!-- END conflicts -->

### Conflicts inside one stage

Stages that draw one question, at two seeds, with two targets. Each one is read (`ignored/spec03/w-none/logs2/within_read.txt`)
and held by the `internal_conflict` trigger below: every one is a choice the question does not fix (a root order, a
witness, a route, a distractor, a hidden parameter, two renderers). The share of colliding draws is not the defect
rate: the choice is drawn on every draw, and a collision only shows when a question repeats.

<!-- BEGIN within -->
| stage | draws | example question | its answers |
|---|---|---|---|
| 6.17.1 | 4 | {{FIND_QUERY}} the x-intercepts of $q(x) = 2x² − 200$? | x = −10, 10 |
| 6.17.2 | 2 | {{FIND_QUERY}} $h$ in $g(x)=−10f(x − 1,000) + 10,000=a f(x-h)+k$? | 1,000 |
| 10.7 | 42 | Two points $P,Q$ have equal powers to two circles. Calculate the radical axis construction. | line PQ |
| 11.4 | 3 | Point $(999, −9)$ is proposed as the intersection of two lines. {{GEOMETRY_DETERMINE_QUERY}} the coordinate check. | valid intersection |
| 16.4 | 30 | Decide whether a smaller positive solution can be forced when zero is permitted. | positive precondition missing |
| 20.1 | 274 | Audit the Rook Polynomials and Board IE leaf with n=1 and colors=10. | 1 |
| 20.2 | 277 | Audit the Burnside Fixed-Point Counting leaf with n=1 and colors=10. | 10 |
| 20.3 | 301 | Audit the Polya-Lite Color Orbits leaf with n=1 and colors=10. | 10 |
| 20.4 | 266 | Audit the Graph Coloring with Constraints leaf with n=1 and colors=10. | 0 |
| 20.5 | 254 | Audit the Matchings and Hall-Lite leaf with n=2 and colors=4. | 1 |
| 20.6 | 263 | Audit the Trees, Prufer-Lite, Degree Sequences leaf with n=1 and colors=10. | 0 |
| 20.8 | 263 | Audit the Generating Functions II leaf with n=1 and colors=10. | 10 |
| 20.9 | 263 | Audit the Partitions and q-lite Products leaf with n=1 and colors=10. | 1 |
| 20.10 | 270 | Audit the Catalan II and Reflection leaf with n=1 and colors=10. | 1 |
| 20.11 | 263 | Audit the Probabilistic Method Seeds leaf with n=1 and colors=10. | 9 |
| 20.12 | 263 | Audit the Extremal Combinatorics Proofs leaf with n=1 and colors=10. | 0 |
| 20.13 | 263 | Audit the Invariant + Coloring Proofs leaf with n=1 and colors=10. | 1 |
| 20.14 | 263 | Audit the Bijection Construction Proofs leaf with n=1 and colors=10. | 0 |
| 20.15 | 271 | Audit the Combinatorics Multi-Lemma Assembly leaf with n=1 and colors=10. | 1 |
<!-- END within -->

### Measured DSL triggers

The census measures the trained DSL corpus directly (Q-DSL audit, orchestrator 2026-11-06), with no none row
needed. Six triggers (`TRIGGERS`): a false numeric equality in a trace line (exact fractions, ported from the
auditor's `inline_check.py`), a wrong answer against an independent oracle (`ANSWER_ORACLES`: 6.16.2), an
internal conflict (one question, two targets inside a stage), constant data (fewer DSL instances than the instance
floor 7 of maintainer ruling 1, W-D83's instance definition, or a computed trace line every draw prints alike), a copy on
half the draws or more (`LEAK_HI` of `scripts/audit_trace_quality.py`; the answer as a whole token, and not when the
question shows two of the stage's answers, a menu), and a certification failure on every census attempt (seeds
1-40). One reading rule of the equality check differs from the auditor's: a slash fraction binds tighter than ÷ and
×, except right after a `/` (so `5/6 ÷ 1/2 = 5/6 × 2` and `3,465÷99/100=3,500` are true, and `1/4/15` is (1/4)/15).
That drops 9.5 from the auditor's parentheses list. Every trigger that fires
on a trained stage has a hand reading (`TRIGGER_READINGS`): hold, or not and why. A stage is released when its
trigger stops firing.

<!-- BEGIN triggers -->
| stage | trigger | held | evidence (seeds 1-400) | reading |
|---|---|---|---|---|
| 6.17.1 | internal_conflict | yes | 4/400 draws; `{{FIND_QUERY}} the x-intercepts of $q(x) = 2x² − 200$?` -> x = −10, 10 | the trace carries data the question does not state: the parent function (\|x\| or x²), the two lines, the power value, the vertex method |
| 6.17.2 | internal_conflict | yes | 2/400 draws; `{{FIND_QUERY}} $h$ in $g(x)=−10f(x − 1,000) + 10,000=a f(x-h)+k$?` -> 1,000 | the trace carries data the question does not state: the parent function (\|x\| or x²), the two lines, the power value, the vertex method |
| 10.7 | internal_conflict | yes | 42/400 draws; `Two points $P,Q$ have equal powers to two circles. Calculate the radical axis construction.` -> line PQ | the trace carries data the question does not state: the parent function (\|x\| or x²), the two lines, the power value, the vertex method |
| 11.4 | internal_conflict | yes | 3/400 draws; `Point $(999, −9)$ is proposed as the intersection of two lines. {{GEOMETRY_DETERMINE_QUERY}} the coordinate ch` -> valid intersection | the trace carries data the question does not state: the parent function (\|x\| or x²), the two lines, the power value, the vertex method |
| 16.4 | internal_conflict | yes | 30/400 draws; `Decide whether a smaller positive solution can be forced when zero is permitted.` -> positive precondition missing | the trace carries data the question does not state: the parent function (\|x\| or x²), the two lines, the power value, the vertex method |
| 18.7 | constant_data | yes | 4 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 18.10 | constant_data | yes | 4 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 18.16 | constant_data | yes | 4 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 19.15 | constant_data | yes | 4 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 19.16 | constant_data | yes | 34 DSL instance(s) over seeds 1-400 (floor 7); computed alike in every draw: `construct: x==8 mod 18`, `lemma: L_crt x≡8 mod 18` | one CRT pair in every draw (`x≡2 mod 6, x≡8 mod 9` → `x≡8 mod 18`): a constant leaf no varying line uses |
| 20.1 | internal_conflict | yes | 274/400 draws; `Audit the Rook Polynomials and Board IE leaf with n=1 and colors=10.` -> 1 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.2 | internal_conflict | yes | 277/400 draws; `Audit the Burnside Fixed-Point Counting leaf with n=1 and colors=10.` -> 10 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.3 | internal_conflict | yes | 301/400 draws; `Audit the Polya-Lite Color Orbits leaf with n=1 and colors=10.` -> 10 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.4 | internal_conflict | yes | 266/400 draws; `Audit the Graph Coloring with Constraints leaf with n=1 and colors=10.` -> 0 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.5 | internal_conflict | yes | 254/400 draws; `Audit the Matchings and Hall-Lite leaf with n=2 and colors=4.` -> 1 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.6 | internal_conflict | yes | 263/400 draws; `Audit the Trees, Prufer-Lite, Degree Sequences leaf with n=1 and colors=10.` -> 0 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.7 | constant_data | yes | 1 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 20.8 | internal_conflict | yes | 263/400 draws; `Audit the Generating Functions II leaf with n=1 and colors=10.` -> 10 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.9 | internal_conflict | yes | 263/400 draws; `Audit the Partitions and q-lite Products leaf with n=1 and colors=10.` -> 1 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.10 | internal_conflict | yes | 270/400 draws; `Audit the Catalan II and Reflection leaf with n=1 and colors=10.` -> 1 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.11 | internal_conflict | yes | 263/400 draws; `Audit the Probabilistic Method Seeds leaf with n=1 and colors=10.` -> 9 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.12 | internal_conflict | yes | 263/400 draws; `Audit the Extremal Combinatorics Proofs leaf with n=1 and colors=10.` -> 0 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.13 | internal_conflict | yes | 263/400 draws; `Audit the Invariant + Coloring Proofs leaf with n=1 and colors=10.` -> 1 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.14 | internal_conflict | yes | 263/400 draws; `Audit the Bijection Construction Proofs leaf with n=1 and colors=10.` -> 0 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 20.15 | internal_conflict | yes | 271/400 draws; `Audit the Combinatorics Multi-Lemma Assembly leaf with n=1 and colors=10.` -> 1 | a case ledger is drawn at random: `construct: witness_ledger=…` or `case: small_edge=true` for one question |
| 21.7 | dsl_copy | no | 211/400 draws print the answer verbatim | the theorem is an equality (central angle = arg(b/a)) or the reduction mod 180° is the identity on half the draws: claim-echo, the 9.2 class the repair-queue rulings keep |
| 21.14 | dsl_copy | no | 209/400 draws print the answer verbatim | the theorem is an equality (central angle = arg(b/a)) or the reduction mod 180° is the identity on half the draws: claim-echo, the 9.2 class the repair-queue rulings keep |
| 21.15 | constant_data | yes | 6 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 24.6 | dsl_copy | no | 400/400 draws print the answer verbatim | a proof target is the claim, and the lines between hold derived values (the residue case factors `n==1 mod 2 -> 2 \| n+3`): the goal==answer rule passes, as for 24.6 |
| 24.14 | dsl_copy | no | 211/400 draws print the answer verbatim | a proof target is the claim, and the lines between hold derived values (the residue case factors `n==1 mod 2 -> 2 \| n+3`): the goal==answer rule passes, as for 24.6 |
| 24.21 | dsl_copy | yes | 400/400 draws print the answer verbatim | the answer is the claim (`k^6 ≥ 0`) and the one line between (`6=2·3 → k^6=(k^3)²`) holds no value the question does not give by substitution (the goal==answer rule of the root CLAUDE.md, as 24.7 was) |
| 25.1 | constant_data | yes | 6 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 26.4 | constant_data | yes | 5 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 26.20 | constant_data | no | 222 DSL instance(s) over seeds 1-400 (floor 7); computed alike in every draw: `eval: 2=2·1 → 2−1=1` | the constant line is fixed by the math or by the stated design, and the varying computation uses it: the last move `2=2·1 → 2−1=1` of every orbit to 1, the base case T(1)=1, the sums of the stated gri |
| 28.9 | constant_data | yes | 6 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 28.14 | constant_data | yes | 2 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 28.15 | constant_data | yes | 2 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.1 | constant_data | yes | 2 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.2 | constant_data | yes | 2 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.3 | constant_data | yes | 2 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.4 | constant_data | yes | 1 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.5 | constant_data | yes | 1 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.6 | constant_data | yes | 1 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.7 | constant_data | yes | 1 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.8 | constant_data | yes | 2 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.9 | constant_data | yes | 2 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 29.10 | constant_data | yes | 1 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 30.5 | constant_data | yes | 3 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 30.10 | dsl_copy | yes | 215/400 draws print the answer verbatim | the generator draws dist(O,l)=R/2 on 215/400 draws, where R²/(2d)=R: the answer copies the stated R |
| 32.14 | dsl_copy | no | 214/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 34.1 | false_equality | no | 214/400 draws, 124 distinct lines; seed 1: `eval: 00: Q=0,P=0,Q=0 → (Q^P)=0^0=0 → φ=0\|0=0` (1 ≠ 0) | `(Q^P)=0^0=0` is Boolean: `^` is ∧ in band 34, and 0 ∧ 0 = 0; the measure reads `^` as a power |
| 38.14 | constant_data | yes | 6 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 39.8 | dsl_copy | no | 213/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 39.12 | dsl_copy | no | 211/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 39.14 | dsl_copy | no | 206/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 39.15 | constant_data | yes | 5 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 40.1 | dsl_copy | no | 213/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 40.3 | constant_data | yes | 6 DSL instance(s) over seeds 1-400 (floor 7) | fewer DSL instances than the instance floor (maintainer ruling 1, D-83): a table of a few question-answer pairs, not the math |
| 40.4 | dsl_copy | no | 204/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 40.8 | dsl_copy | no | 213/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 40.11 | dsl_copy | no | 216/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 54.2.4 | dsl_copy | no | 217/400 draws print the answer verbatim | a verdict word the question names as the alternative or asks about (`or singular if A is not invertible`, `Decide whether ... is diagonalizable`, `Is S an ideal`, `Is H a subgroup`, `Is f irreducible` |
| 55.1 | constant_data | no | 229 DSL instance(s) over seeds 1-400 (floor 7); computed alike in every draw: `use: base: T(1)=1·2/2=1` | the constant line is fixed by the math or by the stated design, and the varying computation uses it: the last move `2=2·1 → 2−1=1` of every orbit to 1, the base case T(1)=1, the sums of the stated gri |
| 78.9 | constant_data | yes | 332 DSL instance(s) over seeds 1-400 (floor 7); computed alike in every draw: `eval: (1/2)·1=1/2; (1/2)·1=1/2`, `eval: H(p,q)=1/2+1/2=1`, `eval: H=1/2+1/2=1` | p=(1/2,1/2) in every draw: the entropy and cross-entropy lines and the answer's `H=1` are constant |
| 78.19 | constant_data | yes | 332 DSL instance(s) over seeds 1-400 (floor 7); computed alike in every draw: `eval: (1/2)·1=1/2; (1/2)·1=1/2`, `eval: H(p,q)=1/2+1/2=1`, `eval: H=1/2+1/2=1` | p=(1/2,1/2) in every draw: the entropy and cross-entropy lines and the answer's `H=1` are constant |
| 83.7 | constant_data | no | 397 DSL instance(s) over seeds 1-400 (floor 7); computed alike in every draw: `eval: \det=4·14−6·6=56−36=20`, `eval: n=4, Σt=0+1+2+3=6`, `eval: Σt²=0²+1²+2²+3²=0+1+4+9=14` | the constant line is fixed by the math or by the stated design, and the varying computation uses it: the last move `2=2·1 → 2−1=1` of every orbit to 1, the base case T(1)=1, the sums of the stated gri |
| 83.15 | constant_data | no | 397 DSL instance(s) over seeds 1-400 (floor 7); computed alike in every draw: `eval: \det=4·14−6·6=56−36=20`, `eval: n=4, Σt=0+1+2+3=6`, `eval: Σt²=0²+1²+2²+3²=0+1+4+9=14` | the constant line is fixed by the math or by the stated design, and the varying computation uses it: the last move `2=2·1 → 2−1=1` of every orbit to 1, the base case T(1)=1, the sums of the stated gri |
<!-- END triggers -->

## 7. The holdout

Trained stages held out of every DSL phase, by class combination and band, and the dry composition before and after.

<!-- BEGIN holdout -->
| classes | stages | by band |
|---|---|---|
| unstated | 137 | 6: 1, 16: 1, 19: 2, 22: 8, 23: 1, 33: 1, 36: 2, 41: 1, 43: 1, 46: 1, 47: 1, 50: 3, 55: 1, 64: 1, 69: 1, 71: 2, 72: 8, 73: 8, 74: 10, 75: 7, 76: 9, 77: 8, 78: 8, 79: 8, 80: 8, 81: 8, 82: 8, 83: 9, 84: 10 |
| constant | 63 | 5: 1, 6: 5, 8: 1, 9: 5, 10: 8, 11: 6, 13: 1, 14: 3, 16: 4, 27: 3, 33: 1, 37: 4, 38: 1, 40: 1, 63: 2, 64: 6, 65: 2, 66: 3, 68: 1, 69: 3, 70: 1, 78: 1 |
| duplicate | 26 | 23: 6, 34: 3, 38: 1, 40: 4, 58: 5, 59: 1, 60: 3, 61: 1, 62: 2 |
| copy | 24 | 5: 1, 6: 4, 7: 3, 10: 2, 11: 1, 12: 1, 19: 1, 25: 1, 26: 2, 28: 1, 47: 1, 50: 1, 60: 1, 63: 1, 69: 2, 76: 1 |
| conflict | 19 | 2: 1, 4: 1, 5: 2, 6: 6, 8: 2, 16: 1, 19: 1, 25: 3, 26: 1, 28: 1 |
| unasked | 16 | 33: 4, 34: 1, 35: 1, 38: 1, 42: 1, 52: 1, 70: 1, 73: 1, 75: 1, 83: 4 |
| constant+constant_data | 15 | 20: 1, 26: 1, 28: 2, 29: 10, 78: 1 |
| mismatch | 15 | 21: 1, 22: 2, 24: 1, 33: 1, 37: 1, 52: 1, 53: 1, 61: 1, 75: 1, 77: 1, 79: 2, 83: 1, 84: 1 |
| unstated+internal_conflict | 14 | 20: 14 |
| constant+unstated | 8 | 11: 1, 67: 3, 68: 2, 69: 1, 70: 1 |
| constant+copy | 7 | 5: 1, 6: 1, 11: 1, 23: 1, 67: 2, 70: 1 |
| constant_data | 6 | 21: 1, 25: 1, 28: 1, 30: 1, 38: 1, 39: 1 |
| meta | 6 | 11: 2, 13: 1, 14: 1, 16: 1, 27: 1 |
| copy+constant_data | 4 | 18: 3, 19: 1 |
| constant+copy+unstated | 2 | 64: 1, 67: 1 |
| constant+meta | 2 | 9: 1, 11: 1 |
| constant+unasked+unstated | 2 | 68: 2 |
| dsl_copy | 2 | 24: 1, 30: 1 |
| internal_conflict | 2 | 6: 2 |
| unasked+conflict | 2 | 38: 2 |
| unstated+constant_data | 2 | 19: 1, 78: 1 |
| constant+copy+internal_conflict | 1 | 11: 1 |
| constant+copy+meta | 1 | 11: 1 |
| constant+copy+meta+internal_conflict | 1 | 10: 1 |
| constant+duplicate | 1 | 40: 1 |
| constant+internal_conflict | 1 | 16: 1 |
| constant+mismatch | 1 | 11: 1 |
| copy+meta | 1 | 11: 1 |
| copy+unstated | 1 | 18: 1 |
| duplicate+constant_data | 1 | 40: 1 |
| unasked+unstated | 1 | 68: 1 |
| unstated+conflict | 1 | 16: 1 |
| **all** | 385 | old stages 1070 -> 704; siblings 180 -> 161 |
<!-- END holdout -->

### Dry composition, every phase

`ignored/spec03/w-none/tools/compose_phases_dry.py` composed both schedules with and without `dsl_holdout:` against
the W-D83 rebuilt pool (`ignored/spec03/w-d83/after2`; the committed pool `data/tool_pool/spec03_b2-84` holds rows of
six untrained stages, which W-D83's composer refuses until the pool is rebuilt). "Members drawn as DSL" counts the
members of every stage with `tool_fraction` below 1.0.

| schedule | phase | holdout | stages | members | members drawn as DSL | tool-stage members | siblings | replay pool |
|---|---|---|---|---|---|---|---|---|
| ideal | A | off | 1020 | 1070 | 1070 | 0 | 0 | 0 |
| ideal | A | on | 656 | 704 | 704 | 0 | 0 | 0 |
| ideal | B | off | 77 | 756 | 180 | 576 | 180 | 1070 |
| ideal | B | on | 77 | 730 | 161 | 569 | 161 | 704 |
| ideal | C | off | 1 | 1250 | 1250 | 0 | 0 | 0 |
| ideal | C | on | 1 | 865 | 865 | 0 | 0 | 0 |
| practical | B | off | 77 | 756 | 180 | 576 | 180 | 0 |
| practical | B | on | 77 | 730 | 161 | 569 | 161 | 0 |

Round 2 (259 held, band 85 trained) was Phase A 1,075 -> 817 members, Phase C 1,255 -> 996, siblings 180 -> 179.
Round 3: band 85 leaves (1,075 -> 1,070 with no holdout), and 312 held stages make Phase A 1,070 -> 767, Phase C
1,250 -> 938, siblings 180 -> 171. At `3f2124b` the five band-33 stages of W-API2's new none rows (33.1, 33.5,
33.6, 33.11 `unasked`, 33.12 `mismatch`) make 317 held: Phase A 762, Phase C 933. The tool members are 569 in both rounds (the duplicate drop is unchanged).
Integration (b9d7fa6 plus eleven waves): 385 held, Phase A 704, Phase C 865, siblings 161. The composer now splits
each tool stage by W-ADM's `admitted_stage_split`; the W-D83 pool has no `split_key`, so each row's key is its bare
question's (`pool_rules.row_split_key`). The live pool `data/tool_pool/spec03_b2-84` composes too once its six
untrained stages (2.10, 2.11, 2.12, 2.16, 2.29, 3.13; ruling 5) are left out, as W-VB76 did: 54 phase-B stages,
holdout on 575 members (161 siblings, 414 tool), Phase A 704, Phase C 865
(`ignored/spec03/integ/compose_dry.log`; the table above is `compose_dry_d83.log`).

Tool rows of held stages (orchestrator ruling 2026-11-06): a stage held for a lane-local or question-level class keeps
its admitted tool rows in its band's tool stage (66 stages, 20,660 rows in that pool; admission vetted each lane on its
own). A stage held as `duplicate of <stage>` trains in no phase: 7 such stages have tool rows, and 1,620 rows leave
the pool's training (23.1: 245, 23.4: 109, 23.6: 109, 23.9: 209, 40.2: 400, 40.5: 274, 40.9: 274;
`ignored/spec03/w-none/logs2/duplicate_tool_rows.txt`). The measurement does not fully support the ruling's reason:
only 23.4, 23.6 and 23.9 (427 rows) and 132 of 40.9's rows repeat a row of the kept stage. 23.1's rows are Lean where
16.11 has Python only, and 38.7 and 38.16, kept for 40.2 and 40.5, have no tool rows at all, so 1,061 dropped rows
appear nowhere else. In the pool, no two stages share a question with another tool response
(`tools/tool_row_conflicts.py`, 198,138 distinct questions, 0 pairs), so the kept tool rows bring no conflict back.

## 8. Spot-check (gate L2)

`none_ledger.py spotcheck --n 30 --k 3 --seed 20261106` picked 30 rows, taking the 15 classes in turn, and drew each
row's stage afresh on seeds 401-800 (not the census seeds). I read the draws of each row against its class. Output:
`ignored/spec03/w-none/logs/spotcheck.txt`.

**Agreement: 29 of 30.** One row was wrong and one reason was too broad:

| # | row | class | verdict |
|---|---|---|---|
| S01 | 14.4 zero_from_additivity | branch | agree: `find f(0)` -> 0; the asked point decides |
| S02 | 2.30.4 negative_mixed_ops_6_7digit | cap | agree: `−50 × 242,566`, operand over the cap |
| S03 | 10.6 construct_radius_check | claim_echo | agree: `PA=66, give PB` -> 66 |
| S04 | 5.11.3 func_domain_squared_boundary | comparator | agree: `1/(x² − 10,000)` -> `x ≠ ±100`, computed |
| S05 | 11.8 reject_missing_cyclic_precondition | constant | agree: `reject Ptolemy use` on 51 of 51 |
| S06 | 6.21.1 model_percent_zero_rate | copy | agree: `15,984 changes by 0%` -> `15,984.00` |
| S07 | 25.4 core | lean_cannot | agree: NNF spelling, 114 answers |
| S08 | 11.15 median_parallel_witness | meta | agree: `construct midpoint M on BC` on 46 of 46 |
| S09 | 24.9 core | mismatch | agree: `n^2 mod 9!=0` is the negated target (§8 B-11) |
| S10 | 14.2 shift_difference_telescopes | not_built | agree: 92 answers, computed |
| S11 | 49.6 rounded_closure_49_6 | reader | agree: prose expression, no `$` span |
| S12 | 31.15 probability_stats_proof_assembly | tool_structure | agree: 31 answers, computed |
| S13 | 38.15 abstract_group_38_15_edge | unasked | agree: `Is H normal in G?` -> `normal;|H|=3,|G|=6` |
| S14 | 20.5 core | unstated | agree: `Choose a deep combinatorics proof shape for …` -> 1 |
| S15 | 66.2 affine_convex_gate | branch | **disagree.** Template 3 says `For the affine function` and pairs with one answer. Now `constant`. |
| S16 | 2.32 pemdas_negative_5_6digit | cap | agree |
| S17 | 39.2 abstract_ring_39_2_edge | claim_echo | agree: `Z_11` -> `char=11` |
| S18 | 6.22.2 measurement_mul_boundary | comparator | agree: written precision is the answer |
| S19 | 27.7 similar_reflect | constant | agree, reason too broad: the `orientation-tagged` template (55 of 400) names the kind only, so the orientation is computed there. Reason now says so. |
| S20 | 25.11 core | copy | agree: `m=143=13*11` -> `13 | 143` |
| S21 | 11.17 locus_circle | lean_cannot | agree: equation answer |
| S22 | 11.15 reject_unneeded_circle | meta | agree |
| S23 | 11.2 menelaus_unit_boundary | mismatch | agree: midpoints D, E give DE ∥ AB, no F, answer 1 |
| S24 | 14.1 positive_domain_legality | not_built | agree: `f(x)+f(1)=x+18` -> 19/2 |
| S25 | 45.4 rounded_closure_45_4 | reader | agree |
| S26 | 25.2 core | tool_structure | agree |
| S27 | 39.12 abstract_ring_39_12 | unasked | agree: `irreducible;deg=3,p=5` |
| S28 | 20.8 core | unstated | agree |
| S29 | 14.5 zero_solution_degeneracy | branch | agree |
| S30 | 2.17 multiply_add | cap | agree |

S15 showed that the form measure cannot see a template that fixes the answer when the instance's math differs per
draw. I added the template measure (§1 Method, step 3) and ran it over every lane-local row. It found one more real
case (14.8, now `constant`) and 13 rows where the instance decides (accepted with the reason in §3).

### Round 2: the rows of bands 58-62 and 67-70

`none_ledger.py spotcheck --n 20 --k 3 --seed 20261107 --stage-re '(5[89]|6[0-2]|6[7-9]|70)\..*'` picked 20 of the
96 new rows, taking the classes in turn, and drew them on seeds 401-800. Output:
`ignored/spec03/w-none/logs2/spotcheck_r2.txt`. **Agreement: 20 of 20.**

| # | row | class | verdict |
|---|---|---|---|
| S01 | 68.2 negative_cycle | constant | agree: `negative cycle` on 112 of 112 |
| S02 | 60.2.1 verified_goal_60_2_1 | copy | agree: `f(0)` of `(4x+9) mod 10` -> 9, the written b |
| S03 | 61.7 verified_goal_61_7 | duplicate_row | agree with the row; the measured groups (§6) decide the hold |
| S04 | 61.2.4 verified_goal_61_2_4 | mismatch | agree: `deg=[3,1,2,0]` is not graphical (the 3 needs three neighbours, one has degree 0) and the answer is 3 |
| S05 | 60.6 verified_goal_60_6 | reader | agree: `(3x+2) mod 6` is prose |
| S06 | 70.3 policy_improvement_tie | unasked | agree: the answer adds `A=0`; 56 of 79 draws give `pi_new={a,b},A=0` |
| S07 | 62.2 proof_assembly | unstated | agree: `x≡19 (31), x≡2 (4)`, target mod 26: the class mod 124 does not fix x mod 26 |
| S08 | 67.3 unbounded_ray | constant | agree: `unbounded` on 101 of 101 |
| S09 | 69.1 gradient_descent_zero_step | copy | agree: `eta=0`, `x_1 = x_0` |
| S10 | 62.4 proof_assembly | duplicate_row | agree with the row |
| S11 | 61.4 verified_goal_61_4 | mismatch | agree: `fix=[75,5,67]`, \|G\|=3: the two non-identity elements are inverses and must fix the same count |
| S12 | 60.2.3 verified_goal_60_2_3 | reader | agree |
| S13 | 68.5 lp_relaxation_gap | unasked | agree: `Return the exact optimum` -> `IP=3; LP=21/4` |
| S14 | 69.7 ml_assembly | unstated | agree: `give the exact answer` names neither `w_1` nor `J_1` |
| S15 | 67.1 singular_constraint_gate | constant | agree: `0 at x=0; singular` on 101 of 101 |
| S16 | 67.1 two_candidate_constraint | copy | agree: `x^2=25` -> `25 at x=-5,5` |
| S17 | 59.2 verified_goal_59_2 | duplicate_row | agree with the row |
| S18 | 68.2 negative_edge_no_cycle | reader | agree: `A->B -4` |
| S19 | 68.4 assignment_tie | unasked | agree: `ties=2` is not asked |
| S20 | 68.5 binary_knapsack | unstated | agree: `weights 5,1,3; values 4,8,2; cap 8` -> 12, but with repeats item 2 eight times gives 64 |

### Round 4: the integration rows (bands 63-64, 72-79)

W-G63, W-VB72 and W-VB76 add 107 none rows, W-LIBFIRST 12 and W-VB80 64; W-GFIX58 and W-GFIX39 remove 26
(689 -> 846). W-DSLB's addendum and W-OPFIX add no none row. After the addendum (22.x equality lanes, 24.7) no
trigger fires on 2.20-2.26, 3.2, 22.x, 23.2, 23.8 or 24.7 in the final census; 22.2 and 22.3 are free, and the
other 22.x stay held by their none rows (`mismatch`, `unstated`). Each new row's class comes from its
note and its wave's family file (§8 of `band-63-64-trig-curved/*.md`, `band-72-75-breadth/verified-goal-72-75.md`,
`band-76-79-breadth/verified-goal-breadth.md`, and QUESTIONS-71-84). Then every one of the 107 rows was drawn
afresh: `none_ledger.py spotcheck --n 200 --k 2 --seed 20261107 --stage-re '(6[34]|7[235-9])\..*'`, seeds 401-800,
output `ignored/spec03/integ/spotcheck_integ.txt`; I read the answer spread and the first draw of each row.
**Agreement: 105 of 107.** The two disagreements are 72.2 and
72.8: their rows say the continuity class is never asked (measured at `3f2124b`), but W-DSLB added the menu
`Answer continuous, removable or jump.` to 400/400 draws. They are `other` (a stale reason), not held, and the
family file needs a new coverage decision for the two lanes.

New rows by class: unstated 59, reader 16, constant 12, other 8, mismatch 4, copy 3, tool_structure 2, unasked 2,
tool_label 1 (77.10: the halving count fixes the verdict, but the DSL lane has 328 instances and no template fixes
its answer). Most `unstated` rows are the old frames of bands 72-79 (GENERIC: no request on 0/400 draws).

W-LIBFIRST drops the Python lanes of 6.9.1-6.9.4 `power_of_power`, `product_rule` and `quotient_rule` (12 rows):
no library call applies an exponent law to a numeric base and keeps the power. Read on the census draws, the DSL
lanes are sound (the question names the rule; 73-99 answers over 100-109 draws per lane, `3^{2} \cdot 3^{6}` ->
`3^{8}`). Class `tool_structure`, not held; no generator moved, so the census stands.

W-VB80 adds 64 rows for bands 80-84 (`band-80-84-breadth/verified-goal-80-84.md`; no generator moved). 42 are the
old frames of 80.1-84.10 (`unstated`: GENERIC, TERM or LABEL-ONLY; a request verb on about a third of the draws,
its object frame text). The siblings: `reader` 8 (80.12-80.14, 81.10, 81.11, 81.13-81.15), `other` 4 (surface
reads: 81.12, 82.12, 84.12, 84.18), `unasked` 4 (83.10, 83.11, 83.13, 83.16), `mismatch` 2 (83.14, 84.14: data the
answer never reads), `tool_structure` 2 (82.13, 82.16: names made from numbers), `lean_cannot` 1 (84.19: G is
never stated), `unstated` 1 (83.9: the eigenvalue order). `spotcheck --n 200 --k 2 --seed 20261107 --stage-re
'8[0-4]\..*'` drew all 64 on seeds 401-800 (`ignored/spec03/integ/spotcheck_vb80.txt`). **Agreement: 64 of 64.**

## 9. Findings outside the holdout

1. **Bands 71-84: most questions ask for nothing.** [QUESTIONS-71-84.md](../02-track-b-curriculum-and-rl/traces/QUESTIONS-71-84.md)
   measured that 104 of 121 stages have no template that asks for the answer (GENERIC). The holdout comes from none
   rows only. W-VB72, W-VB76 and W-VB80 made none rows for the old stages of bands 72-84, so the holdout now holds
   their GENERIC stages.
2. **341 `beside` coverage rows** sit outside this ledger. I did not classify them.
3. **15.15 has a constant stratum beside a tool row:** `expected number of fixed points` -> 1 on 62 of 400 draws.
   15.2 once removed this lane as a constant (`combinatorics/strategy.py` docstring). Not held (the row's reason is a
   tool limit). For the repair queue.
4. **4.11.2's division restore line is false** on 193 of 193 division draws with a restore line (seeds 1-400):
   `$28 ÷ 14 = 2$` and then `$= 20$`, `$dp:1 → 2$`. Held as a conflict with 4.4.6 (§6); the defect is the stage's
   own. For the repair queue.
5. **6.5.3 and 6.5.5 answer unsimplified** (`x = (−10 ± √0)/2`, `x = (0 ± √144)/2`) for "find the roots". Held as an
   unclear conflict part with 6.5.1 and 6.5.2. For the repair queue.
6. **In-stage conflicts** (§6, 48 stages): now read and held (`internal_conflict`).
7. **Released by W-DSLA (integration):** every false-equality reading below stopped firing and is deleted;
   34.1 (Boolean `^`) is the one false_equality left, read as not a defect. Text of round 3: the floor quotient `22 ÷ 7 = 3` in 30 stages of bands 2 and 4 (the auditor counted 27), the
   false `==` claim restated as `$10 = 14$` (2.20-2.23, 2.26), the glued gcd note of 3.13.1-3.13.4. The triggers
   keep firing and the ledger prints them; a reading becomes unused when the fix lands, and the test names it.
8. **6.21.2 answers wrong:** rounded intermediates (`(1.01)^2 = 1.02`) carry into the answer; 532,600·1.01^11 =
    594,204.96 against 594,402.00, and 172 of 288 parsed draws are off by more than 0.5. Held. Filed under
    D-31 (which lists 6.21.2 as a wrong answer) with this measurement; D-51's fix alone is not enough.
9. **26.4 fails certification too** (`unsupported strategy key 'structural_induction'`, 40/40), beside the 26.2 and
    26.3 the auditor found. Held.
10. **Q-DSL W8 releases:** of 32.4, 37.7 and 69.3, the measure releases 32.4 only. 37.7's edge lane has three
    edge-only frames that fix the answer on 24 of 75 draws; every frame of 69.3's singular lane announces the
    rejection (61/61). 69.3's isotropic lane is released (`tool_label`), but the stage stays held by the singular
    lane. 9.8 (one triangle), 10.4 (copy on both lanes) and 10.10 (the template decides the reject lanes) stay
    held. 62.2.4 is `unstated` (which member of the CRT class), a question-level class; it needs the maintainer's ruling on
    whether "the CRT solution" means the least nonnegative member. The maintainer ruled 2026-11-06 that it
    does; W-GFIX58 adds "least" to the question, and 62.2.4 is released when that lands and the ledger reruns.
    Integration: released (W-GFIX58 removes its none row; no trigger fires).
11. **"Decide this" frames** (the D-63 class) are about 12% of the draws of 34.6, 34.8, 34.12, 35.4, 35.8 and 35.13.
   Not held; only partly verified.
12. **Claim-echo rows** (§1): 10.6 ×2, 11.8, 14.4, 39.2 ×2. Not held under the 9.2 ruling.

13. **Integration (2026-11-07), triggers that start to fire:** 21.15 `constant_data` (W-DSLB removed the in-stage
    conflict; the stage now has 6 DSL instances over seeds 1-400, angle_A in {1, 2, 45, 90, 100, 178}°, under the
    floor 7: held). The 39.8, 39.12, 39.14, 40.1, 40.4, 40.8 and 40.11 copies (W-GFIX39 made the answer the verdict
    word, which the yes/no question names; `not_<word>` on 46-49% of draws): not held, read as the 32.14 class.
14. **Band 38 still pads its answers** (ruling 4 named bands 39-40 only). Two conflicts follow: 38.9 with 40.1 and
    38.13 with 40.4 ask one question and answer `not_subgroup;|H|=2,n=10` against `not_subgroup`. 38.9 and 38.13
    are held (`unasked`, and the conflict); 40.1 and 40.4 are released.
15. **40.8 stays held as a duplicate of 39.8.** W-GFIX39 made both answer the verdict only, so they are the same
    stage; the ledger keeps 39.8 and holds 40.8. Its padding reason (`unasked`) is gone.
16. **68.3, 68.4 and 68.6 stay held** by lanes whose reason W-GFIX39 does not change (it changes notation only on
    68.4 `impossible_perfect`): 68.3 `disconnected_graph` (constant) and
    `kruskal_tie` (unstated), 68.4 `assignment_3x3` (unstated), `assignment_tie` (unasked) and `impossible_perfect`
    (constant), 68.6 `exact_cover_infeasible` (constant), `max_cut` and `vertex_cover_matching_bound` (unstated).

## 10. What this ledger does not verify

- The class of a row is checked against draws only at the anchors in §1 step 3, plus the 30-row spot-check. A
  partial defect below the anchors in a row whose note I read correctly but whose lane has other defects is not
  measured.
- The copy measure compares numbers and label-stripped text. It misses copies through a transform it does not know
  (listed and accepted in §3) and cannot judge whether a printed number is the answer by chance.
- Only none rows are classified. Record and `beside` rows, and stages with no coverage row, are out of scope.
- The duplicate measure compares answers and trace bodies at the same seed. Two stages that teach the same skill on
  disjoint instance sets are not found.
- The conflict measure finds two stages only when they draw the same question (byte-identical or the same unspun
  template) on seeds 1-400. Two stages whose question sets meet on rarer instances, or whose questions differ by one
  word while the trace shape differs, are not found.
- The triggers measure what their rules see: an equality between two pure-arithmetic pieces, one oracle (6.16.2),
  a byte-identical or same-template question, a computed line or the instance count, a whole-token copy, a
  certification over seeds 1-40. A false line in prose, a wrong answer with no oracle, and a partial certification
  failure are not found.
