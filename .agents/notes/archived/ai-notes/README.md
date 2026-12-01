# Ai-notes import: frozen history

Status: archived (imported, not authored under the `.agents/notes/` standard)

## Why this subtree exists and why it breaks the taxonomy

`.agents/notes/archived/` normally holds notes written to the class taxonomy
(`feature`, `bug-fix`, `simplification`, `architecture`, `process`, `testing`)
with `yyyy-mm-dd-topic.md` filenames. The 255 files under this `ai-notes/`
subtree do not follow that standard, on purpose, and they never will.

They are a straight copy of the old `Ai-notes/` directory, which was this
project's entire note history before the `.agents/` standard existed. That
directory is real, on disk, and 383 MB, but it is listed in `.gitignore` line
1 — nothing under it is tracked by git. Yet the project `CLAUDE.md` cites five
specific `Ai-notes/...` paths by name and tells agents to read them before
touching certain curriculum areas. On any machine that is not this exact disk
(a fresh clone, the DGX Spark, `user@lean-box`) those paths do not exist and the
references are dead. That is the defect this migration fixes: the prose is
now tracked and reachable from a clone; the 377 MB of non-markdown artifacts
(json/npy/logs/dumps) stayed on the original disk, untouched, ungitignored
change.

Renaming or reclassifying these files into the taxonomy would break every
inbound reference to them (`CLAUDE.md`, source files, tests, configs — see the
inventory below) and would destroy the one piece of metadata that actually
matters here: the date the note was written, which is baked into the original
directory name, not into the file itself.

**These files are frozen imported history. Do not edit them.** If something
here needs correcting or superseding, write a new note in the normal
`.agents/notes/{proposed,implemented,...}/{class}/` tree that says so and
cross-links back to the relevant file(s) under this subtree. Treat a file
under `ai-notes/` the way you would treat a citation: quote it, link it,
never rewrite it in place.

## What the date directories mean

Each top-level directory is a date the note(s) inside were first written
(`MM-DD-YYYY`, with two early exceptions written `YYYY-MM-DD`: `02-02-2025`
and `2026-02-01` — both are kept exactly as they were on disk, typos and all,
because "leave dates alone" is the whole point of this import). Under each
date is one directory per topic worked that day; a single date can carry
several unrelated topics.

**Read before touching the area, per project `CLAUDE.md`:**

| Path (now under this subtree) | Cited for |
|---|---|
| `08-21-2026/NL-Curriculum-Phase/00-the-understanding.md` | NL curriculum work — the four maintainer rulings on datasets-as-shape-reference |
| `08-21-2026/NL-Curriculum-Phase/01-task-list.md` | the ranked shape-coverage worklist task list |
| `08-21-2026/NL-Curriculum-Phase/shape_worklist.json` | the 2,162-entry ranked GSM8K shape worklist itself (488 KB, migrated alongside the prose — see the exception note below) |
| `08-21-2026/Proof-IR-Design/01-design.md` | why the proof IR exists (bands 24-28, not AIME import) |

## Table of the major date directories

One line per date directory: what that day's arc was about, plainest terms.

| Date | Topics (subdirectories) | What it was |
|---|---|---|
| `01-30-2026` | Multiplication-Scratchpad-Fix, SnellOptimizer-v1.1 | Fixed a multiplication trace that skipped its own scratchpad math; shipped an early physics-inspired adaptive-LR optimizer (Snell v1.1). |
| `01-31-2026` | SnellOptimizer-Status-Report, TrustOptimizer-Report | Follow-on optimizer work: Snell's meta-objective was rewarding "more n is always better"; TrustOptimizer v1.3 added a 2D activity x alignment trust classification per parameter. |
| `02-01-2026` | ExperimentalOptimizers, generator-refactor, T044-multiplication-swap | Status roundup of the experimental optimizers (Trust, Snell, DeepNested); start of the config-driven generator refactor (`OperandShape`/`ShapeMatrix`); swapped multiplication from v1 to v2 generators and documented the seed-behavior differences. |
| `02-02-2025` | OrderOfOperations-Analysis, Stage-ID-Lookup-Fix | Audited the PEMDAS generator for narrow coverage; fixed a stage-ID lookup crash caused by a letter-ID vs numeric-ID mismatch between generator registration and the shard manager. |
| `02-02-2026` | ConfigChainLoading | Added run-config chaining: a run config can repeat itself or auto-transition into the next stage's config on completion. |
| `02-06-2026` | Neural-Memory-RCA, Titans-Memory-Deep-Dive | Root-caused catastrophic training collapse in the Titans/TitanMAC neural long-term memory to an unstable gradient path through the straight-through estimator; companion deep-dive reference on the Titans/MIRAS memory mechanism. Titans is since dropped from this project entirely (2026-07-26 pivot). |
| `02-08-2026` | Surprise-Forgetting-Ablation | Ablated surprise-modulated forgetting after it caused a training collapse at stage 2.12.3 (4x3 digit multiplication). |
| `02-17-2026` | ResidualFedOptimizer | Design doc for a learned Lagrangian optimizer driven by the model's own residual stream. |
| `03-14-2026` | cross-cancellation | Implementation tasks for cross-cancelling fraction multiplication before computing the product. |
| `04-27-2026` | LiteralEquations-Spec | Variable-pool spec (single-token Latin/Greek letters, explicit exclusions) for the literal-equations generator. |
| `06-30-2026` | Olympiad-Algebra-Strategy, Stage5-Trace-Contract, Stage6-Algebra2-Bridge, Stage7-8-Redesign, Stage9-11-Geometry-Redesign | The big curriculum-redesign day: fixed the stage 5/6 school-algebra boundary, deprecated `difficulty` as a curriculum lever in favor of explicit stage IDs and trace contracts, extended stage 6 into Algebra 2 (function behavior, sign charts, parameters, identities), redesigned stage 7/8 around strategic substitution and hidden factorization, and rebuilt stage 9-11 geometry traces around a stable proof-state DSL. |
| `07-01-2026` | IMO-Coverage-Gap-Closure, MORPH-Seed-Growth, Olympiad-Strategy-Stages | Moved stage 11-19 from strategy labels to real semantic trace depth; wrote the MORPH seed-growth change spec (function-preserving transplant); designed the geometry validator and canonical proof-state DSL. |
| `07-02-2026` | MORPH-Perf-Workup, MORPH-Seed-Growth, Olympiad-Coverage-Expansion-Spec | Full-stack perf pass on the seed-to-MORPH forgetting run (5090, d768); implemented and validated the Cayley hyper-connections fix; spec'd the next coverage expansion (semantic depth over label coverage) for stage 12-19. |
| `07-03-2026` | Certification-Completion-Goal, MORPH-Blueberry-AB, MORPH-Forgetting-Curve, Olympiad-Certification-Roadmap, Olympiad-Certified-Data-Gate, Post-IMO-Math-Expansion, Trace-Diversity-Closure, Trace-Variety-Audit | The certification day: planned closing the C0/C1 proof islands; ran a size-matched MORPH-vs-blueberry A/B on stage 2.1 (an architectural memorization finding); measured a 20%-replay MORPH forgetting curve; spec'd a fail-closed Z3/Lean certification gate so shape-valid traces can't ship mathematically false; planned the post-IMO expansion into probability, linear algebra, boolean logic, discrete structures, calculus, ML math; audited trace diversity across stages 6-40 and trace variety against the stage 2-4 gold standard. This is the largest date directory on disk (220 MB) because of audit artifact dumps sitting alongside the 76 KB of prose. |
| `07-04-2026` | Rounded-Math-Coverage-Closure, Stage13-24-Diversity-Closure, Stage-3.13.3-Truncation-Fix, Stage5-12-Diversity-Recon, Trace-Canonicality-Regression-Audit | Deepened rounded-closure stages 41-57 by object family (not wording variety); closed diversity gaps for stages 13-24 without opening poisoned shortcuts; root-caused a stall on stage 3.13.3 to 512-token truncation, not to the math being hard; audited stage 5-12 for template diversity; caught a regression where recent passes had increased trace diversity instead of question diversity (traces should stay canonical). |
| `07-05-2026` | RL-Curriculum-Schema, Trace-Guessability-Stage5-6, Ungrounded-Question-Rootcause, Verified-Generator-Goal, Vocab-Map-v3-Triple-Fix | First RL rollout object-model draft; fixed guessable (not knowable-from-the-question) traces in stages 5-6; root-caused the "meta" stages' generic prose that never states its own data; spec'd the next verified-generator buildout; fixed an OOV crash by moving to vocab map v3 with a function-preserving checkpoint migration. |
| `07-06-2026` | RL-Example-Regime | Spec for an RL training regime that adds richer problem surfaces and benign distractors on top of verified generators, starting from stage 5. |
| `07-07-2026` | NonEuclidean-Geometry-Bridge, Notation-Trig-LA-Bridge-Sprint, Post-IMO-Fighter-Build, Stage14-30-Trace-Audit | Proposed stage 64 (projective/affine/inversive/curved geometry); sprinted on trig/complex/linear-algebra notation gaps; ran an 8-subagent audit of the post-IMO "fighter" trace/spec build (344 traces, stages 63-84); triaged a manual trace audit of stages 14-30. |
| `07-08-2026` | Math-PrePretrain-Bench, Optimization-Theory-Coverage, Spaces-Coverage-Backlog, Vocab-Forward-Compatibility | Benchmarked whether math pre-pretraining helps a final NLP+math model (yes, measured); spec'd optimization-theory coverage as high-leverage connective tissue; logged a "spaces" coverage backlog (Euclidean/affine/projective/hyperbolic/etc., already mostly covered); spec'd forward-only compact-vocab compatibility so older checkpoints can resume into later stages. |
| `07-09-2026` | NLP-Olympiad-Transition-Overhaul, NLP-Reasoning-Generalization-Recipe | Proposed making natural-language grounding a first-class data view of the curriculum rather than a bolt-on GSM8K bridge; recorded the literature-derived recipe after GSM8K stuck at ~1.3% across three trace redesigns. |
| `07-10-2026` | NLP-Grounding-RCA, Stage1-Joint-Curriculum, Stage1-NLP-Full-Curriculum, Stage-25-28-Proof-Design, Stage-71-84-Breadth-Plan | RCA'd a step-61000 NLP grounding result (synthetic word-problem views learned, human-authored GSM8K IR did not); wrote the stage-1-to-full-curriculum launch contract; listed pre-launch blockers (growth geometry, curriculum certification); designed the stage 25-28 proof-machinery resequencing; finalized the stage 71-84 breadth-tail plan on the unified colon-DSL (reversing an earlier ledger-dialect decision). |
| `07-12-2026` | Explicit-Euclid-Fraction-Restart | Decided to resume MORPH training from an earlier checkpoint and replace an opaque GCD trace in stages 3.1.1-3.1.3 with an explicit Euclidean-algorithm schema. |
| `07-14-2026` | Checkpoint-ENOSPC-Recovery | Recovered from a disk-full checkpoint save failure; documented which checkpoint was safe to resume from. |
| `07-16-2026` | Generator-Repetition-Audit, Stage-5-Distribution-Repetition | Read-only audit surfacing duplicate-line bugs across 46 generators; found and fixed a stage 5.5.1/5.5.2 bug where a shared helper emitted identical distribute/simplify equations at a zero offset. |
| `07-17-2026` | Stage-6-22-Arithmetic-Split | Split a mixed stage 6.22.3 arithmetic distribution into three sequential substages (formula evaluation, quadratic evaluation, linear equations). |
| `07-19-2026` | Teens-Trace-Grammar | Brief for four parallel agents producing exemplar traces for the stage 12-62 trace-grammar rewrite (pseudo-DSL to canonical validated grammar). This is the single largest topic by file count (44 of the 255 markdown files). |
| `07-22-2026` | DSL-Graded-RL, Proof-Band-Trace-Redesign | Literature review on per-line deterministic process rewards for RL on trace-DSL math models; redesigned proof-band traces for signal density (budget-fitting as a consequence of good design, not the goal). |
| `07-23-2026` | Eigen-Rational-Stages, Stage27-4-Unlearnable-Diagnosis, Stage27-Constant-Answer-Diversity | Added rational-eigenvalue stages 33.13-33.15 (the integer-only lane missed matrices like `[[1,.75],[.75,1]]`); diagnosed a stalled stage 27.4 as an ungrounded operator plus a magic mod-jump, not a hard-math plateau; fixed a stage 27.15 trace that overran the 512-token window before ever emitting its answer tag. |
| `07-24-2026` | Curriculum-Trace-Audit, Verdict-Copy-Leak | The seven-agent audit of bands 36-84 (440 stages) that found large-scale ceremony and leak defects, later re-measured much lower after fixes landed; found and fixed a verdict-copy leak where `goal`/`check` lines stated the answer outright on decide-conversion stages. |
| `07-25-2026` | Frozen-LinAlg-Reopen | Decision to backtrack training to stage 32.8 and reopen everything at or above it for fixing, superseding the earlier "frontier freeze at 36.9" rule for that range. |
| `07-26-2026` | Adversary-Textbook-Source, Proof-Verb-Layer-Design | Idea (not built) for an adversary LoRA that writes harder problems from textbook source chunks; working list for the proof-verb layer, coverage, and tactic-stage repair, with two self-corrections against earlier session claims. |
| `07-29-2026` | Atom-Inventory, Deferred-Stage-Repairs | Built the 443-atom curriculum/RL-action-space inventory across five domains; opened the deferred-stage-repair queue under the "run every stage to completion first, repair after" policy. |
| `08-10-2026` | Band-85-IR-Bridge | Built and measured the typed-IR bridge that turns real dataset samples into certified scratchpads (band 85). |
| `08-12-2026` | Stage-6-22-5-Long-Division | Fixed stage 6.22.5: a long-division step fused quotient-digit selection, multiplication, and subtraction onto one line, hiding an operand; split into three explicit operations. |
| `08-21-2026` | NL-Curriculum-Phase, Proof-IR-Design | The maintainer's four rulings that the NL curriculum is a separate run under its own schedule (datasets are a shape reference, never a corpus); measured that this project's generators cover 0.2% of GSM8K's 2,162 distinct DAG shapes; designed the proof IR for bands 24-28. |
| `08-29-2026` | (vast_migration_plan.md, no subdirectory) | Plan for migrating training runs to Vast.ai and backing up to a remote ZFS server, unrelated to curriculum design. |
| `2026-02-01` | generator-refactor | Status update on the generator refactor (phases 1-6 progress), duplicate-dated alongside `02-01-2026`. |
| `stashed` | (flat files, no subdirectories) | The earliest project history, predating the date-directory convention: monolith refactor, an "STP theorem" note, neural-memory investigation/ablation/hyperparameter tuning, generator architecture, run-config migration, stage 2/3 run logs and substage samples, PEMDAS substages, and phase 6/7 executor and integration summaries. |

## What did not migrate

Only `*.md` files moved here. `Ai-notes/` on disk also holds ~377.6 MB of
non-markdown artifacts (JSON dumps, `.npy` arrays, logs) that this migration
deliberately left in place — they are not prose, not portable in any useful
sense at this size, and not what `CLAUDE.md` cites by name. The one named
exception is `08-21-2026/NL-Curriculum-Phase/shape_worklist.json` (488 KB),
which `CLAUDE.md` cites directly as the ranked shape-coverage worklist; it
was small enough to migrate and sits next to its own prose above.
