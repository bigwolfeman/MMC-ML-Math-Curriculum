# Sample Pipeline

How one training example moves from generator code to a batch tensor. The **product surface** is `ReasoningStep` lines wrapped in the formatter envelope.

## End-to-end flow

```mermaid
flowchart LR
  Gen[ProblemGenerator.generate]
  Prob[Problem]
  Spin[WordSpinner.spin_problem]
  Spun[SpunProblem]
  Fmt[ProblemFormatter.format]
  Form[FormattedProblem]
  Tok[Tokenizer]
  Shard[ShardManager]
  Batch[CurriculumSampler.get_batch]

  Gen --> Prob
  Prob --> Spin
  Spin --> Spun
  Spun --> Fmt
  Fmt --> Form
  Form --> Tok
  Tok --> Shard
  Shard --> Batch
```

Optional gate on shard build (when `require_certification=True`):

```mermaid
flowchart LR
  Prob[Problem] --> Cert[certify_problem]
  Cert -->|reject| Drop[discard_sample]
  Cert -->|accept| Spin[WordSpinner]
```

Certification is **not** always on the live draw path; see [Certification](certification.md).

## Type pipeline

Canonical types in `src/olympiad_data/core/types.py`:

```
Problem → SpunProblem → FormattedProblem → TokenizedProblem (or tensor dict)
```

| Stage | Type | Key fields |
|-------|------|------------|
| Generator output | `Problem` (also `generators/base.py` variant with `cert_payload`) | `question_template`, `steps`, `answer`, `stage`, `domain` |
| After spin | `SpunProblem` | Final question text; **steps unchanged** |
| After format | `FormattedProblem` | Full text with `` `<|S|>` `` / `` `<|A|>` `` markers |
| After tokenize | dict or `TokenizedProblem` | `input_ids`, `attention_mask`, `labels` |

## Generator: emitting traces

Every generator implements `ProblemGenerator.generate_reasoning()` → `tuple[ReasoningStep, ...]`.

Production paths (see [Trace DSL architecture](trace-dsl-architecture.md)):

- Direct `ReasoningStep(content="…")` — early arithmetic
- `Trace(question).given(…).goal(…).…build()` — stages 12+ canonical builder
- Stage‑5 `TraceStep` → `render_reasoning_steps` — algebra invariant traces
- Verified-goal renderers — structured `cert_payload` → visible lines
- `ir.render.render_trace` — IR record → `given/derive/goal` surface

```python
# ReasoningStep carrier (core/types.py)
ReasoningStep(
    content="$7 + 5$",           # training-facing line
    operation="add",             # optional label
    justification=None,          # optional theorem ref
)
```

## Spin: questions only

`src/olympiad_data/language/spinner.py` — `WordSpinner.spin_problem(problem)`:

- Substitutes template slots (`{{COMPUTE_QUERY}}`, names, etc.)
- Varies surface symbols in the **question** via `spin_*` helpers
- Does **not** mutate trace lines

## Format: envelope DSL

`src/olympiad_data/core/formatter.py` — `ProblemFormatter.format(spun_problem)`:

[Question text]  
`` `<|S|>` ``  
`` `<|0|>` `` [Step 0 content]  
`` `<|1|>` `` [Step 1 content]  
…  
`` `<|/S|>` ``  
`` `<|A|>` ``  
[answer]  
`` `<|/A|>` ``

Step markers wrap modulo 10 (`` `<|0|>` ``…`` `<|9|>` `` then repeat). Max 40 steps (`MAX_STEPS` in `core/tokens.py`).

## Tokenize and label mask

Shard path: `src/olympiad_data/datasets/shard_manager.py`

- Tokenizes formatted text
- Masks question tokens in `labels` with `-100` (no loss on question)
- Scratchpad + answer tokens participate in loss
- Answer span gets extra weight via `AnswerTokenWeighter` in the training loop (~5–15×)

## Training wiring

`create_curriculum_training_system()` in `src/train_olympiad.py` sets up:

1. Tokenizer + special tokens from formatter
2. `WordSpinner`, `ProblemFormatter`
3. `ShardManager` — RAM shards per stage, async refill
4. `CurriculumSampler` — 70/30/0 mixing (70/20/10 with `--preview`)
5. `CurriculumState` — grok/loss windows, graduation

Batches reach the loop via `AsyncCurriculumLoader` (prefetch, pin memory).

## Alternate path (not primary)

`SyntheticMathDataset` in `datasets/synthetic.py` generates on-the-fly via `CurriculumMixer` instead of shards. Production training uses the shard path above.

## Key files

| File | Role |
|------|------|
| `generators/base.py` | `ProblemGenerator` ABC, generator `Problem` |
| `generators/registry.py` | `@GeneratorRegistry.register`, `for_stage()` |
| `language/spinner.py` | Question NL variation |
| `core/formatter.py` | Envelope formatting |
| `core/tokens.py` | Structure and step tokens |
| `datasets/shard_manager.py` | Shard cache + optional cert |
| `datasets/curriculum_sampler.py` | Mixing and batch assembly |
