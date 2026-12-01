# Architecture reference docs — incomplete notes

Date: 2026-08-26

## Done

Created `documentation/references/` with eight pages: README, system-overview, sample-pipeline, curriculum-control, config-layers, certification, trace-dsl-architecture, trace-dsl-api. Wired link from `documentation/quickstart.md`.

## Not fixed (stale references elsewhere)

These still mention removed or absorbed paths; left for a separate doc cleanup pass:

- Root `CLAUDE.md` — references `train_with_run_config.py` (absorbed into `train_olympiad.py --run`)
- `docs/ONBOARDING.md` — may reference same
- `documentation/cli-reference.md` — verify run-config CLI wording on next edit

## Possible follow-ups

- Promote a one-page `documentation/architecture.md` hub if references folder grows
- Auto-sync Teens `_OPS` table from code in CI (manual copy for now)
- Add mermaid render smoke test if CI adds markdown lint

## Sanity check

Key paths verified present: `train_olympiad.py::create_curriculum_training_system`, `certifier.py::build_certification_report`, `generators/trace_dsl.py::Trace`, `datasets/curriculum_sampler.py`, `datasets/shard_manager.py`.
