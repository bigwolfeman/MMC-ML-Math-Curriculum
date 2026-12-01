# Agent Note: the cleanup Spec 01 could not reach

Status: implemented

Date: 2026-09-14. Owner: the maintainer. Author: Claude.
Follows: [the Spec 01 dead-code removal](2026-09-05-dead-code-removal.md), whose
delete list was frozen at Step 0 and therefore could not absorb anything found
while executing it.

## Problem

Spec 01 shrank `src/` by 67,668 lines and closed cleanly. Measuring the tree
afterwards found six things it could not have caught, because five of them were
outside its frozen delete list and one was a claim in the spec itself that the
measurement contradicted.

1. **A second dead trainer, inside the package Step 2 cleaned.** Step 2 deleted
   `src/training/`. Its sibling island inside `src/olympiad_data/training/`
   survived: `trainer.py` (`CurriculumTrainer`, 520 lines), `logging.py` (434)
   and `config.py` (`TrainingConfig`, 298). `train_olympiad.py` imports from
   that package and never touches any of them.
2. **The project's own required reading did not ship.** `CLAUDE.md` told agents
   to read five `Ai-notes/...` paths before touching certain areas.
   `git ls-files Ai-notes` returned zero: the tree is gitignored at
   `.gitignore` line 1. An agent on a fresh clone, on the DGX Spark or on
   `user@lean-box` could not follow one reference.
3. **Seventeen definitions of the minus glyph.** Seventeen files each declared
   their own `MINUS` / `_MINUS` / `_UMINUS` / `SCRATCH_MINUS`, while only 11
   modules imported `generators/trace_notation.py`, the module written to own
   exactly that. All 17 agreed on the value, so this was a latent hazard rather
   than a live bug. It is the hazard that already produced the U+2212-versus-
   ASCII grading bug and the mixed-glyph case `trace_notation.py` documents in
   its own header.
4. **`math_tools/` was still there.** Zero importers anywhere, duplicating
   `mathlib/`. Spec 01 recorded the verdict and left the package, because its
   delete list was frozen.
5. **Branches that can never fire.** `teacher_forcing.py` still duck-typed for
   the deleted DeepNestedOptimizer and the deleted Lagrangian optimizer;
   `wandb_logger.py` still read metric keys nothing produces.
6. **444 GB of checkpoints on a drive with 92 GB free.**

## Decision

Six workers, partitioned by file ownership so the merges are copies rather than
conflicts, then one merge pass, one gate, one commit.

**The dead trainer island is deleted**, 1,252 lines. The test that kept
`config.py` alive, `tests/standalone/test_curriculum_training.py`, is split
rather than deleted: seven of its eight classes exercise
`olympiad_data/curriculum/` and `grading.py`, both live, and are kept verbatim.
Only `TestTrainingConfig` and its three tests go.

**The Ai-notes prose is migrated, the artifacts are not.** All 255 markdown
files plus the one cited JSON worklist are copied into
`.agents/notes/archived/ai-notes/`, preserving the original date-directory
layout: 257 files, 4.9 MB, against the 377 MB of npy/json/log artifacts left
where they are. The originals are copied, not moved. Seventy-three references
across 54 files now point at the new location and every one was checked to
resolve on disk.

**The minus glyph has one definition**, `core/text_norm.py::RENDER_MINUS`. Not
`generators/trace_notation.py`, where it used to live: two consumers sit outside
`generators/` and one of them, `core/symbol_spin.py`, is core-layer, so
importing upward would invert the dependency direction. `text_norm.py` already
owned dash handling (`fold_dashes`, `MINUS_VARIANTS`) and is already the bottom
layer. `trace_notation.MINUS` and `symbol_spin.SCRATCH_MINUS` re-export it, so
their existing importers needed no change. A new test,
`tests/generators/test_minus_glyph_single_definition.py`, scans `src/` with
`ast` and fails if an eighteenth definition appears. It was proven to fail: a
rogue `_MINUS = "−"` added to `trig_bridge.py` produced
`AssertionError: Found 2 module-level definitions`, and removing it restored
green.

**`math_tools/` is deleted** on the maintainer's approval, and the false comment in
`certification/oracles/abstract_algebra.py` that claimed the oracle recomputes
through it is rewritten to say what the oracle actually does.

**The unreachable branches are gone.** Both optimizers the tree can construct,
`torch.optim.AdamW` and `morph.training.ademamix_b1zero.AdEMAMixB1Zero`, were
read directly: neither defines `get_last_step_info`, `get_lr_multipliers`,
`set_loss` or `update_residual_stats`. So the `hasattr` branches, the
residual-stats block behind them with its four `.item()` GPU syncs, and the
whole `gen_step_info` consumer in `wandb_logger.py` were all unreachable, and
are removed.

**Nothing is deleted from `checkpoints/`.** That decision is the maintainer's, and the
deliverable is the number he needs plus a tool to act on it:
`scripts/prune_checkpoints.py`, dry-run by default, `--execute` gated behind a
second explicit confirmation flag, honouring a protected list that covers the
two git-LFS files, every checkpoint named by a live config or test, the files
today's migration produced, and the newest checkpoint in every directory.

## Alternatives considered

- **Do this inside Spec 01 as a seventh step.** Rejected. The spec was
  implemented, pushed, and its delete list frozen at Step 0 for a reason: a
  frozen list is what let every step's gate mean something. Growing it after the
  fact would have made the Step 0 baseline retroactively wrong.
- **Move `Ai-notes/` instead of copying it.** Rejected. 377 MB of artifacts have
  no business in git, and a move would have made the prose and its data diverge
  in location for no gain. Copying the markdown costs 4.9 MB and leaves the
  local tree exactly as it was.
- **Reclassify the 255 migrated files into the `.agents/` taxonomy**
  (feature / bug-fix / simplification / architecture / process / testing, with
  `yyyy-mm-dd-topic.md` filenames). Rejected. Renaming would break every inbound
  reference and destroy the date grouping, which is the only index this material
  has. They go under an `ai-notes/` subtree that preserves the original layout,
  with a README stating that the deviation is deliberate and that the files are
  frozen.
- **Also rewrite the 84 generator files that use a bare `"−"` literal inline.**
  Rejected. That is 84 files of churn with real risk, and the single-definition
  test already buys the durable guarantee. The remaining inline literals are
  function-local, not competing module constants.
- **Consolidate the `_fmt` / `_signed` / `_fmt_int` families too.** Rejected on
  measurement: 29 and 14 definitions respectively, but they have different
  signatures and genuinely do different jobs. Same name, different function.
  That is a naming problem, not duplication.
- **Let a worker run the checkpoint prune.** Rejected outright. Deleting
  training artifacts is irreversible and is the user's call. The worker was
  instructed that deleting a single file was a task failure regardless of the
  quality of its analysis, and free space and file count were checked before and
  after to prove it deleted nothing.

## Consequences

| Measure | After Spec 01 | After this round |
|---|---|---|
| `src/` tracked Python lines | 238,477 | 236,835 (−1,642) |
| Minus-glyph definitions | 17 | 1, plus 5 aliases that chain to it |
| Tracked files under `.agents/notes/archived/ai-notes/` | 0 | 257 (4.9 MB) |
| `Ai-notes/` references that resolve from a clone | 0 of 82 | 73 of 73 |
| Dead modules in `olympiad_data/training/` | 3 | 0 |

The curriculum output did not move. The equivalence harness's rollup digest is
byte-identical across the minus-glyph consolidation, which is the change that
could plausibly have altered a rendered trace:
`10f1d0b4f1e49c4b762fcb2b39dc22007900f020ac7fc5e9e3b1277f9cd227ad` before and
after, over 1,208 stages through both the raw generator and the full
tokenization path.

Three things a reader should know:

**`forward_with_hidden_states` stays, and Spec 01's amendment A8 was right.**
Mid-merge it looked dead, because the call in `train_step` is gated on a
`hasattr` that is always false. It is not dead: `_inner_step`, the
`OLYMPIAD_TORCH_PROF=1` profiler path, calls it unconditionally, and
`tests/models/test_morph_seed.py` tests it. Only the gated call in `train_step`
was removed. A8 said the call was unconditional and A8 was describing
`_inner_step`; a loose reading of it nearly cost a live protocol method.

**Two write paths were pointing into what is now a frozen archive.**
`scripts/audit_shape_coverage.py` and `scripts/audit_generator_repetition.py`
both defaulted to writing their output under `Ai-notes/`. Rewriting those to the
archive path would have had them writing into read-only history, so they now
write under `ignored/` instead, which is where the standard puts generated
artifacts.

**The checkpoint number, for when the maintainer wants it.** 682 files, 479 GB. The
already-declared production policy in `configs/trainer/seed_bf16.yaml`
(`keep_last=5`, `keep_every_steps=100000`) reclaims **172 GB**, taking free
space from 92 GB to roughly 264 GB. It is not a new policy; it is the one the
project already chose and never applied retroactively. A related finding, not
diagnosed: `morph_seed_d512_repair_rerun_v2` holds 163 `step_N.pt` files at
unbroken 10,000-step spacing, so the auto-prune wired in on 2026-07-18 never
fired there once. That run trains on a remote box and is rsynced back, which
would bypass a local prune call, but that is a hypothesis and not a measurement.

## What this did not verify

- **No training step was run**, same as Spec 01. The equivalence probe is one
  forward pass. Nothing here proves training dynamics are unchanged.
- **The trimmed optimizer paths were not executed against a live
  `AdEMAMixB1Zero`.** CUDA was off limits because the local GPU is training, so
  that removal rests on reading the optimizer's source, not on running it.
- **The archive README's 37-row table** describes each date directory from an
  actual read of its contents, but at 90-plus subdirectories a line or two may
  mischaracterise an arc whose opening paragraph was misleading.
- **57 `.py`/`.yaml` docstring citations were rewritten mechanically.** Every
  resulting path was checked to exist; none of the surrounding prose was
  re-read for whether the citation is still apt.
- **`scripts/prune_checkpoints.py` has never had `--execute` run**, by design.
  Its dry-run output is verified; its deletion path is not.
