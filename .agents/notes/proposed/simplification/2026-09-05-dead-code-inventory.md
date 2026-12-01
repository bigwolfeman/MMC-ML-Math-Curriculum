# Dead-code inventory, verified against tree at commit b90a3e0 (feature/new), 2026-09-05

Companion evidence for [the dead-code removal note](2026-09-05-dead-code-removal.md).
Produced by a subagent sweep; three of its gitignore claims were wrong and are
corrected inline below (`checkpoints/`, `profile_trace.json`, root `*.log`).

Source audit: `ai-notes/refactor-audit-2026-08-28.md` (dated 2026-08-28, 153 lines).
This document re-checks every claim in it and extends it. All counts below are
measured on the working tree, not copied from the audit.

Import-check method for every row below: `grep -rn <pattern> --include='*.py'
--exclude-dir=.venv --exclude-dir=.claude --exclude-dir=__pycache__
--exclude-dir=.git --exclude-dir=wandb --exclude-dir=.ruff_cache
--exclude-dir=.pytest_cache .` run from the repo root, then hand-filtered to
drop self-matches and comments. `sys.path.insert(0, str(Path(__file__).parent))`
in `train_olympiad.py` puts `src/` on the path, so imports in this repo are
written relative to `src/` (e.g. `from titans_core.opt import ...`), not
`from src.titans_core...`. The two `tests/` files that do use the `src.`
prefix are noted where they occur.

Core set, as given in the task: `src/olympiad_data/{generators,curriculum,
datasets,certification,ir,rl}`, `src/growth`, `src/models/{morph_seed,
blueberry}`, `src/train_olympiad.py`, `src/train_with_run_config.py`,
`configs/`.

---

## Section 1 — "stupid optimizers" (`src/titans_core/opt/`, `src/models/titans_core/opt/`)

| Path | Exists | Files | LOC | Imported by CORE | Imported by other delete-list | Imported by tests |
|---|---|---|---|---|---|---|
| `src/titans_core/opt/lagrangian_optimizer.py` | yes | 1 | 450 | **YES — `train_olympiad.py:3576`** (lazy, inside a function, gated by a CLI flag) | `src/models/titans_core/opt/` duplicate | no |
| `src/models/titans_core/opt/lagrangian_optimizer.py` | yes | 1 | 450 | no direct hit | duplicate of the above, byte-identical size | no |
| `documentation/lagrangian-optimizer.md` | yes | — | 177 | n/a (doc) | n/a | n/a |
| `src/titans_core/opt/snell_optimizer.py` | yes | 1 | 812 | no | no | no |
| `src/titans_core/opt/snell_optimizer_v11.py` | yes | 1 | 742 | no | no | no |
| `src/titans_core/opt/snell_components/` | yes | 8 | 941 | no | no | no |
| `src/titans_core/opt/trust_optimizer.py` | yes | 1 | 648 | **YES — `train_olympiad.py:3617`** (lazy, gated) | `src/models/titans_core/opt/` duplicate | no |
| `src/models/titans_core/opt/trust_optimizer.py` | yes | 1 | 648 | no direct hit | duplicate | no |
| `src/titans_core/opt/deep_nested_optimizer.py` | yes | 1 | 2309 | **YES — `train_olympiad.py:3650,4111`** (lazy, gated) | `src/models/titans_core/opt/deep_nested_optimizer.py`, `src/training/optimizer_factory.py:22` (try/except-guarded) | `tests/standalone/test_spectral_metrics.py` (`from src.titans_core.opt.deep_nested_optimizer import DeepNestedOptimizer`) |
| `src/titans_core/opt/nested_controller.py` | yes | 1 | 138 | no | probably imported internally by `deep_nested_optimizer.py` | no |
| `src/titans_core/opt/dmgd.py` | yes | 1 | 336 | no | `src/models/titans_core/opt/dmgd.py` duplicate | no |
| `src/models/titans_core/opt/dmgd.py` | yes | 1 | 336 | no | duplicate | no |
| `src/titans_core/opt/continuum_optimizer.py` | yes | 1 | 490 | no | no | no |
| `src/titans_core/opt/cms.py` | yes | 1 | 199 | no | no | no |
| `src/titans_core/opt/meta_trainer.py` | yes | 1 | 352 | no | no | no |
| `src/titans_core/opt/weight_spectral.py` | yes | 1 | 306 | **YES — `train_olympiad.py:3861`** (lazy, gated); also `src/training/shared/gradient_tools.py` (try/except-guarded, soft) | — | `tests/standalone/test_spectral_metrics.py` (`from src.titans_core.opt.hessian_spectral import ...` — actually imports the sibling `hessian_spectral`, see next row) |
| `src/titans_core/opt/hessian_spectral.py` | yes | 1 | 296 | no direct hit | — | `tests/standalone/test_spectral_metrics.py` |
| `src/training/optimizer_factory.py` | yes | 1 | 319 | **is itself imported by `train_olympiad.py`** (core); its own titans_core imports (lines 22, 27, 32) are inside `try/except ImportError` — confirmed soft-coupled, matches the audit's "cleanup, don't delete" framing | — | not directly, exercised via training tests |

**Verdict on Section 1:** the audit's file inventory is accurate (all 17 named
files exist, LOC not previously quoted). **The "DELETE" verdict is wrong as
written** for `lagrangian_optimizer.py`, `trust_optimizer.py`,
`deep_nested_optimizer.py` and `weight_spectral.py` — `train_olympiad.py`
(core, explicitly in the preserve list) imports all four by name, lazily,
inside CLI-flag-gated code paths (`--lagrangian-optimizer`,
`--trust-optimizer`, the two `--use-deep-nested-optimizer` sites, and the
spectral-diagnostics path). The audit's own Section 1.2 already prescribes
removing these CLI flags from `train_olympiad.py` in the same change — so the
fix is not wrong, just incompletely stated as "delete the opt/ files" without
naming that `train_olympiad.py` itself is the first blocking site.
`snell_*`, `continuum_optimizer.py`, `cms.py`, `meta_trainer.py`, `dmgd.py`
have no import from anywhere outside `titans_core`/its duplicate — those are
clean deletes.

---

## Section 2 — Titans / TitanMAC / neural long-term memory

| Path | Exists | Files | LOC | Imported by CORE | Imported by other delete-list | Imported by tests |
|---|---|---|---|---|---|---|
| `src/titans_core/` | yes | 43 | 16,575 | **YES, hard, unconditional** — `train_olympiad.py:139-140` (`from titans_core.config import TitanMACConfig`, `from titans_core.models.titanmac import TitanMAC`, module top level, not lazy); `src/models/blueberry/blueberry_llm.py:22` and `blueberry_layers.py:21` (`from titans_core.blocks.norms import RMSNorm`, unconditional); `src/models/titanmac_wrapper.py:38-39`; `src/olympiad_data/training/model_factory.py:32-33` | `src/models/titans_core/` (full duplicate), `src/titans_jepa/` (blocks/attn), `long-term-memory-experiment/src/titanmac_ltm.py` | `tests/training/test_known_fix_regressions.py` (6 sites, `from titans_core.memory.neural_memory import NeuralMemory`), `tests/standalone/test_spectral_metrics.py` |
| `src/models/titans_core/` | yes | 41 | 14,452 | no direct import found outside itself | duplicate of `src/titans_core/` | no |
| `src/titans_jepa/` | yes | 21 | 8,002 | `src/models/__init__.py:53-58` — **guarded**, wrapped in `try/except ImportError`; `train_olympiad.py`'s use is also guarded (`load_jepa_components()`, try/except) | no | no |
| `long-term-memory-experiment/` | yes | 5 .py (23 tracked files total) | 2,171 | no | no | no |
| `src/models/titanmac_wrapper.py` | yes | 1 | 323 | **YES, hard, unconditional** — `src/models/__init__.py:46` (`from .titanmac_wrapper import create_titanmac, TitanMACWrapper`, **not** guarded, unlike the titans_jepa and morph_seed imports three lines below it) | — | no |
| `src/training/ar/memory_health.py` | yes | 1 | 86 | no | self-referential only (`src/training/ar/__init__.py:12`) | no |
| `src/benchmark_triton_attention.py` | yes | 1 | 664 | no (zero importers anywhere) | — | no |
| `src/profile_backward.py` | yes | 1 | 495 | no (zero importers anywhere) | — | no |
| `diagnostics/debug_neural_memory.py` | yes | 1 | 87 | no | — | no |
| `scripts/memory_ablation_examples.sh` | yes | — | 261 | n/a | last commit 2026-01-27 | n/a |
| `scripts/verify/VERIFY-MEMORY-FIX.sh` | yes | — | 83 | n/a | last commit 2026-02-01 | n/a |
| `scripts/verify/VERIFY-FIXES.sh` | yes | — | 57 | n/a | last commit 2026-02-01 | n/a |
| `src/training/curriculum/graduation.py` | yes | 1 (of 6 in dir) | 442 | no | contains the `model.neural_memory.reset_momentum()` call the audit names | no |
| `src/training/ar/eval_metrics.py` | yes | 1 | 110 | no | — | no |
| `src/training/ar/generation.py` | yes | 1 | 79 | no | — | no |
| `configs/olympiad_120m.yaml` | yes | — | 223 | referenced 40x repo-wide — **this file itself is core config, not a delete target**; the audit only asks to remove 4 keys from it | — | — |

**Verdict on Section 2:** the directory/file inventory is accurate. **Four
real BLOCKERS found, not disclosed by the audit as blockers** (see Blockers
section below): `train_olympiad.py` cannot even be imported after deleting
`src/titans_core/`, and `src/models/__init__.py` cannot be imported after
deleting either `src/titans_core/` (via `titanmac_wrapper.py`) or
`src/models/mulberry/` — which cascades to breaking `ModelRegistry` for
**every** model, including the two the audit calls core (`blueberry`,
`morph_seed`). `titans_jepa` is correctly identified as safely deletable —
its only production call site is already `try/except`-guarded.

---

## Section 3 — non-teacher-forcing paths and the legacy `src/training/` framework

| Path | Exists | Files | LOC | Imported by CORE | Imported by other delete-list | Imported by tests |
|---|---|---|---|---|---|---|
| `src/olympiad_data/training/professor_forcing.py` | yes | 1 | 1,741 | **YES** — `src/olympiad_data/rl/model_adapter.py:305`, but inside `try/except (TypeError, ImportError)`, used only to register a class for `torch.serialization.safe_globals` on checkpoint load, with a working fallback. Soft coupling, not a hard blocker. | `src/olympiad_data/training/__init__.py:67`, `discriminator.py:41`, `model_factory.py` | 8 test files (`tests/training/conftest.py`, `conftest_pipeline.py`, `test_grading_termination.py`, `test_hydra_stage1_runtime.py`, `test_runtime_vocab_checkpoint_load.py`, `test_causal_loss_alignment.py`, `tests/training/shared/test_batch_types.py`) |
| `src/olympiad_data/training/discriminator.py` | yes | 1 | 272 | no direct core hit | `professor_forcing.py:41`, `model_factory.py:34` | `tests/training/conftest_pipeline.py` |
| `src/olympiad_data/training/model_factory.py:202` | yes, confirmed exact — line 202 is `) -> Tuple[TitanMAC, ProfessorForcingDiscriminator]:`, the return-type annotation of `create_olympiad_model()` | — | — | imports `titans_core` (lines 32-33, unconditional, **audit doesn't name these lines**) and `discriminator` (line 34) | — | not directly tested |
| `src/training/ar/forcing_modes.py` | yes | 1 | 43 | no | self-referential (`src/training/ar/__init__.py:11`) | no |
| `src/training/ar/jepa.py` | yes | 1 | 52 | no | no | no |
| `src/train_diffusion.py` | yes | 1 | 689 | no (zero importers) | imports `training.diffusion` | no |
| `src/training/diffusion/` | yes | 5 | 483 | no | `train_diffusion.py`, `src/models/mulberry/mulberry_wrapper.py:146-147` (lazy) | no |
| `src/models/mulberry/` | yes | 6 | 962 | **YES, hard, unconditional** — `src/models/__init__.py:49` (`from .mulberry import MulberryWrapper, create_mulberry`, not guarded) | `configs/mulberry_88m.yaml` (123 LOC, still present, referenced by 3 files) | no test file references `mulberry` at all (case-insensitive grep, zero hits) |
| `configs/mulberry_88m.yaml` | yes | — | 123 | n/a | referenced 3x | — |
| `src/training/morpheus/` | yes | 24 | 16,064 | no | contains `sequential_train.py` (1,393 LOC), `train.py` (1,727 LOC), `act_loss_integration_example.py` (500 LOC), `gradient_curriculum-fixed.py` (803 LOC) as named, plus 20 more files the audit doesn't name individually (`act_loss.py` 75,144 bytes ≈ largest single file in the repo, `aime_dataset_processor.py`, `dataset_validation.py` + a 207KB `dataset_validation.zip` sitting next to it, `curriculum_plugins/` — 6 files, 3,889 LOC, confirmed **zero importers anywhere** by independent grep, see "audit missed" below) | last commit to `train.py`/`sequential_train.py`: 2026-01-12 | no |
| `src/training/ar/` | yes | 7 | 481 | no | — | no |
| `src/training/curriculum/` | yes | 6 | 1,116 | no — **not the same package as `src/olympiad_data/curriculum/`, which IS core; name collision only** | contains `graduation.py` (Section 2) | no |
| `src/training/args/` | yes | 5 | 224 | no | — | no |

**Verdict on Section 3:** file inventory accurate. One real blocker
(`src/models/mulberry/` via `src/models/__init__.py:49`, same failure mode as
`titanmac_wrapper.py`). `professor_forcing.py`/`discriminator.py` are more
entangled than the audit implies — 8 test files import them directly (not
just the RL adapter's soft, guarded use) — so "remove/deprecate" needs the
test suite touched in the same change, not just three source files.

---

## Section 4 — other dead code, scratchpads

| Path | Exists | Size | Tracked files | Gitignored | Action given | Verified verdict |
|---|---|---|---|---|---|---|
| `scratchpad/` | yes | 64M | 0 | **yes** | DELETE | **STALE as a delete target** — it is already gitignored, so "delete" changes nothing tracked; it holds 43 live-looking one-off audit/fix scripts (`gate_f31.py`...`gate_fam18.py`, `theater_detector.py`, `trace_audit.py`) and 2 subdirs the audit doesn't enumerate (`fighter-audit/`, `fighter-fix/`, `qdiversity/`, `qdiversity_stage11/`, `trace_snr/` — 5 subdirs measured, audit said "9") |
| `experiments/` | yes | 29G | 0 | **yes** | ARCHIVE/DELETE | already gitignored; 19 .py files, 5,409 LOC, still on disk (checkpoints, baselines, logs) — nothing to do at the git level, disk cleanup only |
| `archive/` | yes | 100K | 0 | **yes** | ARCHIVE/DELETE | already gitignored; trivially small |
| `diagnostics/` | yes | 52K | 7 | no | DELETE | accurate — 6 .py files (981 LOC) + 1 .md, zero importers found for any of them |
| `docs/` | yes | 168K | 13 | no | **DELETE ("completely empty")** | **FALSE, confirmed stale.** `docs/v2/` (11 files, a live v2 spec: data contract, mathematical actions, curriculum, checkpoint retraining, RL environment, evaluation, migration, examples, decisions, pilot lessons) and `docs/experiments/planned/2026-09-05-v2-checkpoint-retraining.md` both exist, last commit 2026-09-05 — the SAME DAY this audit-verification was run, and a week after the audit itself (2026-08-28). `docs/` was not empty even loosely near the audit date; this is either a directory the auditor never `ls`'d or a race with concurrent work. |
| `specs/` | yes | 316K | 8 | no | ARCHIVE | accurate, 3 subdirs (`1-generator-refactor`, `2-logging-refactor`, `3-diffusion-training`), all pre-pivot |
| Multiple entrypoints | see below | — | — | — | CONSOLIDATE | see Training Entrypoints table |

---

## Section 6 — execution-plan test cleanup

| Path | Exists | Files | LOC | Notes |
|---|---|---|---|---|
| `tests/standalone/test_memory_*.py` | **NO glob match** | 0 | 0 | No file under `tests/standalone/` matches `test_memory_*`. `tests/standalone/` has 9 files, 2,366 LOC total, none named `test_memory_*` — **audit names a file pattern that does not exist in the tree.** Closest real candidates: none found; the memory-related test content lives in `tests/training/test_known_fix_regressions.py` (not under `standalone/`). |
| `tests/standalone/test_spectral_metrics.py` | yes | 1 | 308 | accurate — imports `src.titans_core.opt.deep_nested_optimizer` and `hessian_spectral` directly |
| `tests/training/curriculum/` | yes | 3 | 820 | exists — need to distinguish from `tests/training/test_*curriculum*` files testing `olympiad_data.curriculum` (core); did not open individual files to attribute each to legacy-vs-core; flagged for hand review before deletion |
| `tests/training/shared/` | yes | 4 | 1,010 | exists; one file (`test_batch_types.py`) imports `olympiad_data.training.professor_forcing.TrainingBatch` directly — deleting `professor_forcing.py` breaks this test file too, not just source |
| `tests/generators/`, `tests/rl/`, `tests/vocab/` (core, keep) | all exist | — | — | not separately re-audited; out of scope since audit marks them keep |

---

## Blockers — a delete-list path imported by a CORE path

Every row here means: deleting the named path breaks something the audit
itself says must not be damaged.

| Delete-list path | Core importer | Exact import | Guarded? |
|---|---|---|---|
| `src/titans_core/` | `src/train_olympiad.py` | line 139: `from titans_core.config import TitanMACConfig`<br>line 140: `from titans_core.models.titanmac import TitanMAC` | **NO** — module-level, unconditional. Deleting `src/titans_core/` makes `train_olympiad.py` fail at import time, before any code runs. |
| `src/titans_core/` (specifically `blocks/norms.py`) | `src/models/blueberry/blueberry_llm.py` | line 22: `from titans_core.blocks.norms import RMSNorm` | **NO** — unconditional. `blueberry` is explicitly named CORE by the audit; it cannot be imported without `titans_core.blocks.norms` today. |
| `src/titans_core/` (same) | `src/models/blueberry/blueberry_layers.py` | line 21: `from titans_core.blocks.norms import RMSNorm` | **NO** — same. |
| `src/models/titanmac_wrapper.py` (and transitively `src/titans_core/`) | `src/models/__init__.py` | line 46: `from .titanmac_wrapper import create_titanmac, TitanMACWrapper` | **NO** — unconditional, unlike the `titans_jepa` (line 53) and `morph_seed` (line 63) imports three and seventeen lines below it, which ARE wrapped in `try/except ImportError`. Because Python executes a package's `__init__.py` top to bottom and aborts the whole module on an unhandled exception, an `ImportError` here means line 48 (`from .blueberry import ...`) and line 64 (`from .morph_seed import ...`) never execute — **deleting `titans_core` or `titanmac_wrapper.py` without fixing this line breaks `ModelRegistry` for every model, including the two the audit calls core.** |
| `src/models/mulberry/` | `src/models/__init__.py` | line 49: `from .mulberry import MulberryWrapper, create_mulberry` | **NO** — same failure mode as the row above, independently. |
| `src/titans_core/` | `src/olympiad_data/training/model_factory.py` | lines 32-33: `from titans_core.config import TitanMACConfig`, `from titans_core.models.titanmac import TitanMAC` | **NO** — unconditional at module top. `olympiad_data/training/` is not in the task's literal core-set list, but it is imported unconditionally by `train_olympiad.py` (`from olympiad_data.training...` — confirmed elsewhere in the same file) and holds the professor-forcing machinery the RL adapter also touches, so it is core-adjacent in practice even though the task's core-set enumeration omits it. |
| `src/titans_core/opt/{lagrangian_optimizer,trust_optimizer,deep_nested_optimizer,weight_spectral}.py` | `src/train_olympiad.py` | lines 3576, 3617, 3650, 3861, 4111 | Lazy (inside function bodies, gated by CLI flags like `--lagrangian-optimizer`) — **not** a hard import-time blocker, but a runtime `ModuleNotFoundError` the moment a user passes one of the flags the audit's own Section 1.2 says to delete in the *same* change. Sequencing matters: remove the flags first, or the CLI still advertises them. |
| `src/training/diffusion/` | `src/models/mulberry/mulberry_wrapper.py` | lines 146-147, lazy | Soft — only hit if a mulberry diffusion-sampling code path runs. Not core, since `mulberry` itself isn't core, but shows the delete-list has internal cross-dependencies (`mulberry` → `training/diffusion`) beyond what audit Section 3 draws. |

**Count: 6 hard (unconditional, import-time) blockers, 2 soft/lazy
couplings that need CLI-flag removal sequencing.**

---

## Staleness flagged in the audit

1. **`docs/` is not empty.** Audit (2026-08-28) says "Completely empty
   directory ... DELETE." Measured now: 13 tracked files, 168K, most recent
   commit 2026-09-05 (`docs/v2/` — 11-file v2 spec; `docs/experiments/planned/`
   — an experiment predictions file). This is the CLAUDE.md-documented
   "NL curriculum is a separate run" work landing in `docs/`, not `documentation/`.
2. **`src/train_with_run_config.py` does not exist.** The audit's Section 5
   core diagram and Section 6 consolidation list both name it as a thing to
   keep/consolidate toward. `git log` shows it was deleted in commit `32f2792`
   ("deprecated script removed") on **2026-02-02** — nearly seven months
   before the audit was written. `CLAUDE.md` (checked into the repo, read by
   every agent session) still documents it as "Training with run config
   system (newer)": `python src/train_with_run_config.py --run stage2_debug`
   — that command has not worked since February. This is a stale claim in
   both the audit and the project's own onboarding doc, not just the audit.
3. **`tests/standalone/test_memory_*.py` does not match any file.** No
   glob hit under `tests/standalone/`.
4. **`documentation/` (1,138 tracked files, 8.9M) is not mentioned anywhere
   in the audit**, despite `documentation/lagrangian-optimizer.md` being
   individually named in Section 1 as a delete target — the audit reached
   into this directory for one file but never surveyed it. See "audit missed"
   below; it turns out to be mostly a generated stage-glossary dump, not
   dead, but the audit's silence about the directory as a whole is the gap.

---

## Extended inventory — what the audit did not list

### Top-level directory/file verdicts

| Entry | Verdict | Notes |
|---|---|---|
| `3-21-training.md` | dead-candidate | 1 tracked file, last commit 2026-03-21, orphan training note at repo root |
| `.agents/` | docs | 10 tracked files; the project's canonical notes tree per CLAUDE.md |
| `ai-notes/` (lowercase) | docs | 2 tracked files, 32K — holds this very audit plus presumably one more |
| `Ai-notes/` (capital) | docs, **gitignored, untracked** | 383M on disk, 0 tracked files — huge, entirely local, referenced constantly by CLAUDE.md/MEMORY.md but carries zero git history |
| `archive/` | dead-candidate | see Section 4 |
| `autocatalytic_analysis_batch/` | unknown | not inspected in depth; not in git status, not named by audit |
| `.beads/` | config | tool-local state dir (permissions `700`), not a code path |
| `checkpoint-blueberry-stage-2/`, `checkpoint-grokked-format-titanmac/` | dead-candidate | two loose top-level checkpoint dirs outside the main `checkpoints/` tree, named after retired experiments |
| `checkpoints/` | config/data | 442G on disk, 1 tracked file (`completed_stage_3.15.4_step_952001.pt`, 1.4G, force-added in `2cdc602`). **Gitignored** (`.gitignore:14,207`); `git status --untracked-files=all checkpoints` reports zero entries. The original sweep's "not gitignored" claim was wrong. |
| `configs/` | core | see Configs table below |
| `data/` | core/data | not deeply inspected; excluded from audit scope, flagged for a future pass |
| `diagnostics/` | dead-candidate | see Section 4 |
| `docs/` | docs, **live** | see staleness #1 |
| `documentation/` | docs, **mostly live** | 1,138 tracked files; `documentation/references/stages/` (1,131 of them) is generated output of `scripts/generate_stage_glossary.py`, not a dead dump — audit never looked here |
| `experiments/` | dead-candidate | see Section 4 |
| `generated_samples/` | data | 12M, 3 tracked files, not gitignored |
| `guide/` | unknown | not inspected; not named by audit |
| `Incomplete/` | unknown | not inspected; name alone suggests scratch work, not named by audit |
| `logs/` | dead-candidate | loose top-level log dir |
| `long-term-memory-experiment/` | dead-candidate | see Section 2 |
| `outputs/` | config/data | 12M, 0 tracked files, **gitignored** |
| `.pixi/`, `pixi.lock`, `pixi.toml` | config | alternate/legacy package manager config alongside `requirements.txt` + `.venv` — worth asking the maintainer which one is authoritative |
| `.planning/` | unknown | not inspected |
| `.playwright-mcp/` | tool-local | MCP tool state |
| `profile_trace.json` | dead-candidate | 114M single file at repo root, dated 2026-01-12. Gitignored (`.gitignore:240`); disk cleanup only. |
| `README.md`, `QUICKSTART.md`, `LICENSE` | docs | standard, keep |
| `RUN.sh`, `RUN-ANSWER-WEIGHTING-TEST.sh` | dead-candidate | both last touched 2026-01-25, 7+ months stale relative to the 2026-08-01 `train_olympiad.py` |
| `scratchpad/` | dead-candidate, gitignored | see Section 4 |
| `scripts/` | live tooling, see breakdown below | |
| `specs/` | dead-candidate (archive) | see Section 4 |
| `src/` | core+delete-list, see counts below | |
| `test_verification_steps.py` (repo root, not under `tests/`) | dead-candidate | root-level, outside the `tests/` tree entirely, last commit 2026-02-04 |
| `tests/` | core | 295 test files total |
| `tools/` | unknown | not inspected; not named by audit |
| `training-20260130-*.log` (4 files) | dead-candidate | loose training logs at repo root, up to 234K each; gitignored (`.gitignore:74`), disk cleanup only |
| `.venv/` | tooling | correct, ignore |
| `verify_division_substages.py`, `verify_pemdas_substages.py`, `verify_substages_2_29.py` | dead-candidate | 3 root-level one-off verification scripts, all last touched 2026-02-03, all outside `tests/` and `scripts/` |
| `vlt.toml`, `vlt.toml.example` | config | live, vlt project config |
| `wandb/` (711 subdirs), `wandb_metrics.csv` (832K) | data | run artifacts, not code |

### Zero-importer Python modules under `src/` (excluding `generators/`)

Method: for every tracked `.py` file under `src/` except `generators/` and
`__init__.py` files, search the whole repo (py/sh/yaml/md, same exclude list
as above) for the module's basename as a whole-word match, outside the file
itself. This is a heuristic (misses re-exports through unrelated names,
slightly over-counts on short/common basenames — filtered to basenames ≥4
chars) but every hit below was spot-checked.

**8 zero-importer files found, all inside the already-flagged
`src/training/morpheus/` tree** — an independent method landing on the exact
directory the audit names, which corroborates the audit's Section 3.2 claim
rather than contradicting it:

| File | LOC | has `__main__` |
|---|---|---|
| `src/training/morpheus/aime_dataset_processor.py` | 1,023 | yes |
| `src/training/morpheus/dataset_validation.py` | 1,243 | yes |
| `src/training/morpheus/curriculum_plugins/advanced_algebra_domain.py` | 607 | no |
| `src/training/morpheus/curriculum_plugins/combinatorics_domain.py` | 651 | no |
| `src/training/morpheus/curriculum_plugins/competition_geometry_domain.py` | 605 | no |
| `src/training/morpheus/curriculum_plugins/language_domain.py` | 394 | no |
| `src/training/morpheus/curriculum_plugins/math_domain.py` | 994 | no |
| `src/training/morpheus/curriculum_plugins/number_theory_domain.py` | 635 | no |

The `curriculum_plugins/` subdirectory (3,889 LOC across 5 files) is entirely
unreferenced — not even by the rest of `src/training/morpheus/` itself — and
the audit never named it individually.

`generators/__init__.py` (206 lines) transitively imports every domain
subpackage (`algebra`, `arithmetic`, `geometry`, `number_theory`,
`combinatorics`, `decimals`, `fractions`, `boolean_logic`, `rounded_closure`,
`verified_goal*`, `proof_machinery*`, etc. — 23 top-level `from
olympiad_data.generators import <subpackage>` lines), and each subpackage has
its own `__init__.py` that imports its child modules in turn (spot-checked
`algebra/__init__.py` 190 lines, `arithmetic/__init__.py` 119 lines,
`geometry/__init__.py` 237 lines — all present and non-trivial). Registration
is wired correctly; no evidence of an orphaned generator file from this pass.

### Training entrypoints

| Entrypoint | LOC | Last commit | Status |
|---|---|---|---|
| `src/train_olympiad.py` | 6,156 | **2026-08-01** | live, the actual entrypoint |
| `src/train_curriculum.py` | 420 | 2026-06-30 | **zero importers anywhere in the repo** except the audit document itself; not wired to any script, test, or config |
| `src/train_diffusion.py` | 689 | 2026-03-22 | zero importers; diffusion path is dead per audit, confirmed |
| `src/training/morpheus/train.py` | 1,727 | 2026-01-12 | zero importers (see above) |
| `src/training/morpheus/sequential_train.py` | 1,393 | 2026-01-12 | zero importers |
| `src/train_with_run_config.py` | — | **deleted 2026-02-02** | does not exist; see staleness #2 |

**Five training entrypoints exist in some form (one deleted), one is live.**
The audit's "consolidate into `train_with_run_config.py` / `train_olympiad.py`"
plan is half moot — one of its two consolidation targets has been gone for
seven months.

### `scripts/` breakdown

71 tracked files total (56 at top level + 15 across 5 subdirectories:
`verify/` 2, `analysis/` 5, `profiling/` 4, `monitoring/` 1, `eval_configs/` 3).

| Group | Count | Examples | Character |
|---|---|---|---|
| Audit harnesses | ~16 | `audit_answer_collision.py`, `audit_trace_quality.py` (2026-07-25), `audit_shape_coverage.py`, `audit_trace_snr.py`, `audit_generator_repetition.py` | live, referenced throughout CLAUDE.md/MEMORY.md as the standing detectors |
| Curriculum/build tooling | ~15 | `build_stage1_counterfactuals.py`, `compose_certified_ir.py`, `export_ir_views_shards.py`, `seal_pretokenized_shards.py`, `generate_stage_glossary.py` (2026-08-26) | live |
| RL/eval | ~9 | `rl_gsm8k_train.py`, `rl_gsm8k_batched.py`, `eval_ir_ladder.py`, `eval_general_benchmarks.py` | live |
| Ops/run management | ~6 | `rollback_curriculum_stage.py` (2026-08-01), `backup_and_prune_daemon.py` (2026-09-03), `repair_tracker_start_steps.py`, `promote_stage1_checkpoint.py` | live, recent |
| Profiling | 4 (`profiling/`) + `nsys_profile.py`, `detailed_profile.py`, `profile_memory.py`, `profile_training.py` | one-off diagnostic scripts, several reference the titans_core/memory path the audit wants gone (`scripts/profile_memory.py` hit the `titans_core` grep above) | mixed |
| **Named-for-deletion, verified** | 2 | `memory_ablation_examples.sh` (2026-01-27), `scripts/verify/{VERIFY-MEMORY-FIX,VERIFY-FIXES}.sh` (2026-02-01) | all 3+ months older than every other file sampled in `scripts/` — genuinely stale, confirmed |
| `scripts/verify/` | 2 | both named above | both stale |
| `scripts/monitoring/watchdog.sh` | 1 | not inspected in depth | unknown |
| `scripts/eval_configs/` | 3 | `d512_math_seed*.py`, `d768_prelude_seed.py` | not inspected in depth |

### Configs

`configs/` has 11 subdirectories plus ~16 loose top-level YAML files.

- `configs/model/`, `configs/train/`, `configs/trainer/` initially looked
  orphaned (0 raw path-string hits), but this is a **false signal** — they are
  Hydra config groups referenced by bare name via `defaults:` lists in other
  configs (e.g. `configs/morph_seed_2x_d384.yaml` composes
  `morph_seed_d512_full_vocab`; confirmed by grep for the basename without
  extension). Not orphaned.
- `configs/grow_nlp.yaml` is the default Hydra `config_name` for
  `src/grow_seed_nlp.py` (`@hydra.main(..., config_name="grow_nlp")`) — a bare
  default, so it naturally shows 0 cross-references from other files. Not
  orphaned.
- `configs/morph_seed_512_math_fp_noret.yaml`, `configs/morph_seed_512_stage1.yaml`,
  `configs/morph_seed_depth_d256_5pre.yaml` show **zero references anywhere**
  except their own `checkpoint_dir` string, and no wrapper script names them
  as a `--config-name`. Last commits 2026-07-02 to 2026-07-18 (7-9 weeks
  stale at audit time). Plausibly orphaned one-off run configs — not proven
  dead, since Hydra configs are commonly invoked by CLI flag with no
  in-repo trace, but worth a direct question to the maintainer rather than a
  confident verdict either way.
- `configs/curriculum/`, `configs/runs/` (37 files), `configs/rl/`,
  `configs/data_build/` all show live references from core code.

### Note trees

| Tree | Tracked files | On-disk size | Gitignored |
|---|---|---|---|
| `.agents/` | 10 | 120K | no |
| `ai-notes/` (lowercase) | 2 | 32K | no |
| `Ai-notes/` (capital) | 0 | 383M | **yes** |

Three parallel note trees exist simultaneously. Not judged for content
quality — sizes only, as scoped.

### Large non-code directories

| Directory | Size | Tracked files | Gitignored |
|---|---|---|---|
| `generated_samples/` | 12M | 3 | no |
| `outputs/` | 12M | 0 | yes |
| `checkpoints/` | **442G** | 1 | yes (`.gitignore:14,207`) |
| `experiments/` | 29G | 0 | yes |
| `archive/` | 100K | 0 | yes |
| `scratchpad/` | 64M | 0 | yes |
| `specs/` | 316K | 8 | no |
| `lab/`, `ignored/` | — | — | **do not exist** — the CLAUDE.md-documented tiers for throwaway spikes and local clones are not actually present in this repo |

### `vlt coderag dead-code` tool output

Ran `vlt coderag status`: index last built **2026-01-18** (177 files, 3,682
chunks, 2,107 graph nodes) — eight months stale relative to the 2026-07-26
pivot and this audit, covering a small fraction of the ~1,500+ Python files
now in the repo. Running `vlt coderag dead-code` against this stale index
returned a hard error, not results:

```
Error finding dead code: Runtime exception: Trying to a create a vector with ANY
type. This should not happen. Data type is expected to be resolved during
binding.
```

No usable tool output. Re-indexing was not attempted (out of scope for a
read-only audit task and of uncertain runtime); this is a known gap, not a
finding about the codebase.

### Total tracked Python under `src/`, by classification

| Bucket | Files | LOC |
|---|---|---|
| Core set (generators, curriculum, datasets, certification, ir, rl, growth, models/morph_seed, models/blueberry, train_olympiad.py) | 326 | 210,437 |
| Delete-list (titans_core ×2, titans_jepa, titanmac_wrapper.py, training/{ar,curriculum,args,morpheus,diffusion}, benchmark_triton_attention.py, profile_backward.py, olympiad_data/training/{professor_forcing,discriminator}.py, train_diffusion.py, models/mulberry) | 164 | 62,543 |
| Unclassified (olympiad_data/{audit,core,language,mathlib,math_tools,runs,symbolic,traces,utils,vocab,training-minus-2-files}, models/{hrm,base.py,registry.py,__init__.py}, training/{shared,optimizer_factory.py,__init__.py}, grow_seed_nlp.py, train_curriculum.py, profile_dataloader.py) | 107 | 33,189 |
| **Total tracked `.py` under `src/`** | **597** | **306,169** |

`src/olympiad_data/runs/` (7 files, 3,732 LOC) falls in "unclassified" by the
task's literal core-set list, despite CLAUDE.md documenting it as part of the
run-configuration architecture and `train_olympiad.py` importing it directly
(`from olympiad_data.runs import load_run_config, ...`). Worth reconciling:
either the task's core-set definition or CLAUDE.md's is incomplete.
