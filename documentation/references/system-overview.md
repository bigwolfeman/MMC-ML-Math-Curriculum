# System Overview

Olympiad-AI has three load-bearing pillars on the data side and one training loop. The **Trace DSL** is not a cosmetic wrapper — it is the supervised target the model learns to produce.

## Three pillars

```mermaid
flowchart TB
  subgraph dataGen [DataGeneration]
    Registry[GeneratorRegistry]
    TraceDSL[TraceDSL_stack]
    Cert[Certification]
    Surface[Spin_Format_Tokenize]
  end

  subgraph train [Training]
    Shards[ShardManager]
    Sampler[CurriculumSampler]
    Loop[train_olympiad]
  end

  Model[Model_black_box]

  Registry --> TraceDSL
  TraceDSL --> Cert
  Cert --> Surface
  Surface --> Shards
  Shards --> Sampler
  Sampler --> Loop
  Loop --> Model
  Loop -->|eval_and_graduate| Sampler
```

| Pillar | Package | Role |
|--------|---------|------|
| **Generators** | `src/olympiad_data/generators/` | Produce `Problem` objects with question template, `ReasoningStep` trace, answer |
| **Trace DSL** | `generators/trace_dsl.py`, `traces/`, `ir/render.py` | Defines and validates scratchpad content; see [Trace DSL architecture](trace-dsl-architecture.md) |
| **Certification** | `src/olympiad_data/certification/` | Fail-closed gate: trace shape + answer consistency via verifiers and oracles |
| **Training** | `src/train_olympiad.py`, `datasets/` | Shard cache, curriculum mixing, completion tracking, checkpointing |

## Model black box

Training calls into `OlympiadModel` via `ModelRegistry`. The loop cares about:

- `forward(input_ids, labels=…)` → loss
- `generate(...)` for `gen_em` / AIME-style eval
- `hidden_size`, `vocab_size` for wiring

Architecture choice (TitanMAC vs dense baseline) does not change the data pipeline.

## NL vs trace split

| Channel | Variation | Why |
|---------|-----------|-----|
| **Question** | Heavy spin via `WordSpinner` | Parsing robustness; model sees many phrasings |
| **Trace** | Canonical; no word spin | Stable next-token targets; high signal-to-noise |

Scratchpads use pure mathematical notation (UTF‑8 / LaTeX), not English prose. See [Trace DSL API](trace-dsl-api.md) and `generators/CLAUDE.md`.

## Pretraining contract (one sentence)

The **question fixes trace shape** (which steps, in which order); **computation produces the values**. If two valid traces exist for the same question, the stage is unlearnable. Full contract: root `CLAUDE.md`.

## Main entry point

```
src/train_olympiad.py
  → load RunConfig (configs/runs/*.yaml) or legacy YAML
  → create_curriculum_training_system()
  → AsyncCurriculumLoader → training step → eval → CompletionTracker → graduate
```

Legacy docs may mention `train_with_run_config.py`; that path is absorbed into `train_olympiad.py --run <name>`.

## Next pages

- [Sample pipeline](sample-pipeline.md) — step-by-step from `generate()` to batch tensors
- [Curriculum control](curriculum-control.md) — stage progression and mixing
- [Trace DSL architecture](trace-dsl-architecture.md) — envelope, dialects, IR backends
