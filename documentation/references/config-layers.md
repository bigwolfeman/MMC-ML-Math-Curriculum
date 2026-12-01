# Config Layers

Four configuration layers stack on top of each other. Confusing them is a common onboarding failure.

```mermaid
flowchart TB
  Run[RunConfig_YAML]
  Curr[CurriculumStageConfig]
  Gen[GeneratorV2_StageConfig]
  Model[ModelConfig_YAML]

  Run -->|"which stages, when, completion"| Train[train_mmc]
  Curr -->|"domain metadata, mastery"| Mixer[CurriculumSampler]
  Gen -->|"operand shapes, strategies"| Registry[GeneratorRegistry]
  Model -->|"hidden_size, vocab"| Train
```

## Layer comparison

| Layer | Location | Controls | Example |
|-------|----------|----------|---------|
| **Run** | `configs/runs/*.yaml` | Stage order, completion criteria, checkpoint timing, batch/LR overrides | `stage2_full.yaml` sequences `"2.1"`, `"2.2"`, … |
| **Curriculum stage** | `curriculum/stages.py` | Domains, step bounds, mastery thresholds, word-problem ratios, digit limits | `StageConfig` for stage 2 substages |
| **Generator V2** | `generators/config/types.py`, `generators/config/*_stages/` | `OperandShape`, `ShapeMatrix`, difficulty tiers, `reasoning_strategy`, `problem_type` | `ADDITION_2A_CONFIG` in `arithmetic_stages/addition.py` |
| **Model** | `configs/mmc_120m.yaml` | Architecture hyperparameters (black box for this doc set) | Hidden size, layers, attention |

Run and curriculum both mention "stage" but at different abstraction levels:

- **Run** answers: *train 2.1, then 2.2, graduate on gen_em*
- **Curriculum** answers: *stage 2 covers arithmetic domains with these step limits*
- **Generator config** answers: *this 2.1 generator emits `### × #` shapes with carry traces*

## Run config schema

`src/mmc/runs/schema.py`:

```python
RunConfig(
    stages=[StageSpec(stage_id="2.1", completion=..., checkpoint=...)],
    default_completion=CompletionCriteria(mode="aime_accuracy", ...),
    default_checkpoint=CheckpointStrategy(mode="on_complete"),
    ...
)
```

`CompletionCriteria` modes: `aime_accuracy`, `steps`, `loss`, `token_budget`, `samples`.

`CheckpointStrategy` modes: `interval`, `on_complete`, `on_enter`, `never`.

## Generator V2 config

`StageConfig` in `generators/config/types.py`:

- `stage_id` — must match generator `.stage` property
- `shape_matrix` — `OperandShape` combinations + commutative flag
- `difficulty_tiers` — operand ranges per tier
- `reasoning_strategy` — links to `generators/reasoning/` strategy class
- `problem_type` — certification / typing string

Thin generator subclasses (e.g. `addition_v2.py`) bind config → `BinaryOpGenerator`.

Deep dive: [docs/generator-architecture.md](../../docs/generator-architecture.md).

## Model config

Loaded by `train_mmc.py` from `--config configs/mmc_120m.yaml`. Does not affect trace shape or generator selection.

## Hydra bridge

Optional Hydra entry (`--hydra`) flattens run + model via `mmc/training/hydra_runtime.py`. Same underlying `RunConfig` / training dict.

## Related

- [Curriculum control](curriculum-control.md) — how run schedule drives training
- [generators.md](../generators.md) — registration and folder map
