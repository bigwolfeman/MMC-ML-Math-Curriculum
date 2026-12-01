# Agent Note: rename the package from olympiad_data to mmc

Status: implemented

Date: 2026-11-30. Owner: the maintainer. Author: Claude (public-release prep). Ruling: the maintainer, 2026-11-30:
"Olympiad ai is confusing when this covers more than just that."

## Problem

The project, its package (`olympiad_data`), its entry script (`train_olympiad.py`), its env vars (`OLYMPIAD_*`)
and its certification policy (`olympiad_certified`) were named for olympiad math. The curriculum runs from
two-digit addition to measure theory and category theory, and the policy certifies every band. The name told a new
reader the wrong scope. The repository was going public as MMC (ML Math Curriculum).

## Decision

- The project identity is renamed: `src/olympiad_data` -> `src/mmc`, `src/train_olympiad.py` -> `src/train_mmc.py`,
  `configs/olympiad_120m.yaml` -> `configs/mmc_120m.yaml`, `OlympiadModel*` -> `MMCModel*`,
  `create_olympiad_model` -> `create_mmc_model`, the Lean library `OlympiadLean` -> `MMCLean`, `OLYMPIAD_*` env vars
  -> `MMC_*`, policy `olympiad_certified` -> `curriculum_certified`, `olympiad_vocabulary` ->
  `structure_vocabulary`, and tmp, lock, schema and wandb names `olympiad-*` -> `mmc-*`.
- Kept, because they are data or interface keys, or name olympiad-level math: generator ids and module names
  (`olympiad_capstone`, `proof_olympiad_geometry_19_9`, `olympiad_expansion`), stage names, the data-source names
  `olympiad` and `olympiad_tool` (sampler state and metric keys), `olympiad_formal_preview`, `olympiad_bands`,
  `olympiad_math` (the shard name the MORPH repo reads), and the remote Lean project path
  `/mnt/bigdata/olympiad/lean`.
- `mmc.legacy_names` is the one home of every pre-rename spelling. Importing `mmc` registers an import alias so a
  pickle that names `olympiad_data.<module>.<Class>` resolves to the same module object under `mmc`.
  `training.checkpoint_io.load_training_checkpoint` allow-lists `TeacherForcingConfig` under both paths for
  `weights_only` loads. `certification.policy.get_certification_policy` maps `olympiad_certified` to
  `curriculum_certified`, the value an old checkpoint's resolved config carries. Nothing new is written under an
  old name. Guard: `tests/training/test_legacy_names.py`.
- The release checkpoints on the Hub (`bigwolfe/mmc-checkpoints`) were re-saved under the new module paths and
  config values, every tensor checked bit-identical, so they load without the alias.

## Alternatives considered

- **Rename only the prose and README, keep the package name.** Rejected: every import, command and env var in the
  README would still say olympiad, which is the confusion the ruling names.
- **Rename every token containing "olympiad", generator ids included.** Rejected: generator ids, data-source names
  and the MORPH shard name are keys in schedules, sealed shards, checkpoint sampler state, golden refs and another
  repository. Renaming them breaks resume and interop, and "olympiad" is the correct name for that math.
- **Keep a stub `olympiad_data` package that re-exports `mmc`.** Rejected: a second package tree in `src/` keeps
  the old name visible and lets new code import it. The import alias does the same job for unpickling only.
- **Migrate every old checkpoint on disk instead of an alias.** Rejected: about 440 GB of local checkpoints, and a
  migration would rewrite files that the alias can read as they are.

## Consequences

- Old checkpoints load unchanged through both the `weights_only` loader and plain `torch.load`.
- Local caches keyed by the census input digest (the none ledger) were regenerated; only the digest moved.
- External runners that set `OLYMPIAD_LEAN_HOST`, `OLYMPIAD_REPO` or the other `OLYMPIAD_*` variables must set the
  `MMC_*` names. New wandb runs log to `mmc-*` project names.
