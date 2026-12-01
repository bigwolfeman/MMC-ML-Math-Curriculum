# Curriculum Control

How training selects stages, mixes batches, and graduates. The live implementation is in `train_olympiad.py`; `RunExecutor` packages the same pattern for tests but is not the primary entry.

## Control plane

```mermaid
flowchart TD
  RunYAML[configs/runs/*.yaml] --> RunConfig
  RunConfig --> StageSpec[StageSpec_list]
  StageSpec --> Tracker[CompletionTracker_per_stage]
  Loop[Training_loop] --> Tracker
  Loop --> Eval[gen_em_eval]
  Eval --> Tracker
  Tracker -->|complete| Graduate[CurriculumState.graduate]
  Graduate --> Sampler[CurriculumSampler]
  Sampler --> Registry[GeneratorRegistry.for_stage]
  Registry --> Generate[generator.generate]
```

## Run schedule

**Run configs** (`configs/runs/*.yaml` → `runs/schema.py`):

- Ordered list of `StageSpec` entries with decimal stage IDs (`"2.1"`, `"2.12.1"`, bundles like `bundle.*`)
- Per-stage or default `CompletionCriteria` and `CheckpointStrategy`
- Optional training overrides (batch size, LR, eval cadence)

Loader: `runs/loader.py`. Example: `configs/runs/stage2_full.yaml`.

Entry: `python src/train_olympiad.py --run stage2_full`

## Three meanings of "stage"

| Meaning | Where | Controls |
|---------|-------|------------|
| **Run schedule ID** | `StageSpec.stage_id` in run YAML | Order, completion, checkpoints |
| **Generator registry ID** | `ProblemGenerator.stage` property | Which generators `for_stage()` returns |
| **Curriculum metadata** | `curriculum/stages.py` | Domains, step bounds, mastery thresholds, digit limits |

These often share the same string (e.g. `"2.1"`) but serve different jobs. See [Config layers](config-layers.md).

## Generator selection

`GeneratorRegistry.for_stage(stage_id)`:

- Decorator registration: `@GeneratorRegistry.register("name")`
- Index built at import time from generator `.stage` and `.domain`
- Resolves legacy letter IDs via `LEGACY_STAGE_MAP`
- Random choice among matching generators → `generate(difficulty=…)`

Import side effect: `olympiad_data.generators` subpackages must be imported for registration.

## Batch mixing

`CurriculumSampler` (`datasets/curriculum_sampler.py`) pulls from RAM shards:

| Bucket | Default share | With `--preview` |
|--------|---------------|------------------|
| Current stage | 70% | 70% |
| Review (past stages) | 30% | 20% |
| Preview (next stage) | 0% | 10% |

Per-stage overrides possible via `StageSpec.current_focus_pct` / `review_pct`.

--preview needs looser graduation requirements, as some portion of what the model is graded on is stuff it 
hasn't seen enough of yet. This flag can help with reducing training time if you cap 
only to a loss value for graduation.
The previews at the start of every stage has mostly deprecated this flag.

## Completion criteria

`CompletionTracker` (`runs/completion.py`) modes from `CompletionCriteria`:

| Mode | Graduates when |
|------|----------------|
| `aime_accuracy` | Consecutive eval windows hit target `gen_em` |
| `steps` | Fixed step count |
| `loss` | Loss threshold |
| `token_budget` | Token budget exhausted |
| `samples` | Sample count reached |

Eval drives `aime_accuracy`: free-run generate from question → normalize answer → exact match.

## Graduation and rebuild

On stage complete:

1. `CompletionTracker.check()` returns true
2. `CurriculumState.graduate(force=True)` advances stage pointer
3. Sampler / async loader rebuilt for new stage mix
4. Checkpoint saved (strategy from `CheckpointStrategy`)

`CurriculumState` (`curriculum/state.py`) also tracks grok windows, loss trends, regression guards.

## Stage ordering helper

`curriculum/stages.py` — `get_next_stage()`, `STAGE_CONFIGS`, `SUBSTAGE_CONFIGS` for metadata and progression helpers. Schedule composition vs registry consistency: `curriculum/schedule_compose.py`.

Full substage glossary with samples: [Stage glossary](stages/README.md).

## Metrics that matter

| Metric | Meaning |
|--------|---------|
| `gen_em` | Free-run exact answer match (primary graduation signal) |
| `gen_answerable` | Model produced a parseable answer |
| `tf_accuracy` | Teacher-forced accuracy on eval batch |

Answer tokens inside `` `<|A|>` ``…`` `<|/A|>` `` are loss-weighted higher (~5–15× via `--answer-weight`).

## Related

- [Config layers](config-layers.md) — run vs curriculum vs generator configs
- [Stage glossary](stages/README.md) — all substages with sample docs
- [Sample pipeline](sample-pipeline.md) — shard → sampler → batch
- [System overview](system-overview.md) — full picture
