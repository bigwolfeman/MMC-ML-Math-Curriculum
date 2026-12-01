# datasets/

Training batches are formed here, not in `train_olympiad.py` (its
`collate_fn` serves only the dummy-data path).

- `CurriculumSampler.draw_records(n)` draws n unpadded records with the
  current/review/preview (and auxiliary) mixing. `get_batch(n)` is
  `draw_records(n)` plus a right-pad collate; its output must stay
  byte-identical when you touch either half.
- Training calls `CurriculumSampler.next_training_batch(batch_size)`, never
  `get_batch` directly. With `SamplerConfig.dynamic_batching.enabled` it
  returns token-budget batches from `batching.py` (variable B, a
  `loss_scale` for the backward pass); otherwise it is `get_batch`.
- `sampler.state_dict()` is the exact consumed-data state the trainer
  checkpoints and rolls back to at curriculum boundaries. Anything that holds
  drawn-but-unemitted records (the batcher's window) must live in it.
- `AsyncCurriculumLoader` serializes every sampler call under one lock and
  records `sampler_state_after` per batch. No GPU work on this side.
- Agent Note for batching:
  `.agents/notes/proposed/architecture/2026-09-26-dynamic-token-budget-batching.md`.
- Tool variants (Spec 02 §7.1.3, `tool_variants.py`): off at
  `tool_variant_fraction=0` (default), and then no RNG draw, record key,
  batch field or state key changes (golden digests in
  `tests/datasets/test_tool_variants.py`). On, the hook is
  `draw_records` -> `_draw_tool_positions`: after the normal category/stage
  draws, current-slice positions become rows of the admitted pool by an exact
  per-stage quota (`floor(f*n)` of the first n draws), row choice on its own
  RNG. Records then carry `channel`; `collate_records(channel_aware=True)`
  emits `tool_rows` [B], which the answer weighter reads (tool `<|A|>` weight
  1.0). Tool rows are tokenized as-is with the base tokenizer (tier masking
  would turn code into `<|mask|>`) and are never truncated.
- In tags mode the pool needs `<|tool|>`/`<|/tool|>` in the trainer tokenizer.
  Neither StarCoder2 nor SmolLM2 has them, so tags-mode tool variants raise
  until Spec 02 P-01 adds the tokens and resizes the embedding. In think_boxed
  mode the tokenizer builder adds the configured `tool_open`/`tool_close`.
- Record format (`data.record_format`, `core/record_format.py`): `mode: tags`
  (default) is byte-identical to before (golden digests and a base-commit
  formatter comparison in `tests/datasets/test_record_format_identity.py`).
  `mode: think_boxed` (SmolLM2 runs): the formatter writes `<think>` trace
  lines without step numbers, `\boxed{answer}` and the base EOS; the answer
  span is a character span, so shard rows, tool rows and NLP rows carry a
  per-token `answer_mask` and `collate_records(answer_spans=True)` emits
  `answer_mask` [B, T] through `SamplerBatch`, `PrefetchedBatch` and
  `TrainingBatch`. The sampler reads the mode from
  `shard_manager.formatter.record_format`. Tool pools re-render admitted rows
  in the configured tokens (`ToolRecordPool(record_format=...)`).
  `synthetic.answer_span_mask` is the ONE token rule for the boxed span
  (shards and `SyntheticMathDataset` both call it; `synthetic` hosts it, as it
  hosts the length gate, because `shard_manager` imports `synthetic`).
  `SyntheticMathDataset` tokenizes a think_boxed record with offsets exactly as
  the shards do (`tests/datasets/test_record_format_readers.py` compares them);
  `create_training_dataset(record_format=...)` builds think_boxed data.
- Tool pools in the record format (Spec 03 §3.1): a Python row must carry `response` (its program's stdout,
  written by admission) or the pool raises with the file and line; the pool renders
  `render_tool(question, tool, body, response)` and the answer mask is the response content
  (`RecordFormat.response_span`), refused if a token straddles its edge. A Lean row (R-1) must carry `response` (the
  kernel output) and `answer_spans` + `answer_rule` (admission's `lean_answer_marks`); its mask is
  `token_answer_mask_spans` over those spans, and an empty span list trains at weight 1. The pool never runs
  programs: response == stdout or kernel output is admission's check.
- Stage mixes (`SamplerConfig.stage_mixes`, `runs.schema.StageMix`, from a
  phased run config): a mixed stage draws `web_text_pct` from the auxiliary
  source, `new_pct` from its members (tool share `tool_fraction`, exact quota
  keyed `<stage>::<member>`), `replay_pct` uniformly from the stage's own
  `replay_stages` window as DSL rows, with no adaptive weighting and no
  fallback to the current stage when a replay shard is cold (the draw
  generates it). A tool-only stage raises on a member without training rows
  rather than drawing its DSL rows. Measured shares:
  `tests/datasets/test_stage_mix.py`.
- Held-out tool rows: `ToolRecordPool(holdout_modulus=m)` holds out rows whose
  split key is a multiple of m (`is_heldout_row`; W-ADM: rows that share a
  question, program or instance share a key; `rows` never returns them,
  `heldout_rows` does); `get_heldout_batch` builds the loss-graduation batch
  from them plus fresh-seed DSL rows, at the stage's tool share, without
  touching sampler state. The tool rows walk the stage's units (its
  `StageMix.member_groups`, else one per member) round-robin; with more units
  than tool rows each eval scores a seeded sample (walking from unit 0 never
  scored members past the batch size: band 2 has 52, the batch 25).
- `StageMix.member_groups`: a current draw picks a group uniformly, then a
  member of it (`_select_bundle_member`); the sampler refuses groups that do
  not partition the stage's members.
- Backward lookback of an unmixed stage keeps only stages the run schedules
  earlier (`run_stage_positions`/`member_first_positions`).
- `sample_draw.py` is the one draw path of the shard builder AND the tool path. A stage trains on every
  generator `for_stage` returns (`_generate_shard` assigns `rng.choice(generators)` per sample), so the tool
  path draws them all: `stage_generator_names` (index = registry order) and `check_draw_keys` (a tool draw is
  keyed (stage, lane, seed); two generators drawing one lane at one seed raise `DrawKeyCollision`). See
  STYLE §6.5 in `docs/specs/02-track-b-curriculum-and-rl/traces/STYLE.md`.
