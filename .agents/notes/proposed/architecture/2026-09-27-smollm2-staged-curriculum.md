# Agent Note: SmolLM2 staged curriculum (DSL pass, tool pass, recovery, RL)

Status: proposed

Date: 2026-09-27. Owner: the maintainer. Author: Claude (orchestrator). vlt thread
`trace-design` (entries 309 onward). Spec: `docs/specs/02-track-b-curriculum-and-rl.md`
(this note changes its §2.3 special tokens and its stage-1 schedule shape).

## Problem

Spec 02 trains `HuggingFaceTB/SmolLM2-135M` on the Olympiad curriculum and on
tool records (a variant question, a Python or Lean body, a guess). Four facts
force a new run design:

1. SmolLM2 has no chain-of-thought or tool tokens. Its 17 special tokens are
   `<|endoftext|>`, `<|im_start|>`, `<|im_end|>`, code-repository tokens and the
   Jupyter set (measured 2026-09-27 from the cached tokenizer; `<think>` encodes
   as 3 ordinary tokens).
2. The step numbering `<|0|>`-`<|9|>` and the `<|S|>`/`<|A|>` tags are this
   project's inventions. The end model is an instruction-following 1-4B model;
   project-private tokens do not transfer.
3. The existing schedule graduates a stage after 6 consecutive 100% evals. That
   is slow, and 100% exact match is not the target for a base model we will
   later recover on web text and train with RL.
4. 170 sibling stages and the 13 half-drop siblings (HD-A, HD-B) are new data
   that must not be spliced into the middle of the old schedule.

## Proposal

The maintainer's rulings, 2026-09-27:

### Tokens (industry standard; a model may overload them)
- Chain of thought: `<think>` ... `</think>` (DeepSeek-R1, Qwen3, SmolLM3).
  The DSL trace lines go inside it, **with no step numbering**.
- Tool call: `<tool_call>` ... `</tool_call>` (Hermes, Qwen2.5/3, SmolLM3); the
  first line names the tool (`python` or `lean`). The maintainer said "<tool>"; the
  orchestrator proposed the standard `<tool_call>` spelling (pending
  confirmation; one config string).
- Answer: `\boxed{...}` as plain text at the end. The answer span is found by
  character offsets, not by a special token.
- New tokens are added to the tokenizer (resize, C-14). The final list and ids
  go to the run manifest.

### The ideal pipeline (build this; the curriculum YAML selects phases)
1. **Phase A, DSL pass.** The existing math curriculum, all old stages, band
   order, DSL traces in `<think>`, no step numbers, answer in `\boxed{}`.
2. **Phase B, tool pass.** Start over at band 2 and walk the bands again on the
   Python/Lean forms, full weight updates. Per band: the tool records of its
   stages, then that band's sibling stages (their tool forms and their DSL
   forms). Mixture 80% new (tool records + sibling stages) and 20% replay of
   old DSL records.
3. **Phase C, recovery.** A mixture of all generated data with web text, to
   recover general language ability.
4. **Phase D, RL.** Out of scope for this note (the `rl/` stack).

The practical full run under compute limits drops Phase A and the 20% replay
and trains Phase B on new data only. It is a second YAML, not a code path.

### Graduation
Loss-based (`CompletionCriteria.mode = "loss"`): a stage graduates when its loss
on the stage sample falls below a threshold. Default `0.001`, a YAML value per
phase (the maintainer: "like 0.01, maybe 0.001-0.0001; 0.00003 is perfect grok"). A
per-stage step cap (`timeout_steps`) stops a stage from stalling the run and is
logged as not graduated.

### Schedule placement
All new data trains after the existing schedule (the maintainer: "Everything will train
at the end"). The old production schedule
(`configs/curriculum/stage1_joint_then_full.yaml`) is not edited. The
schedule-coverage tests must accept a stage that is scheduled in any production
curriculum config, not only the old one.

## Alternatives considered

- **Jupyter tokens** (`<jupyter_code>`, `<jupyter_text>`) as tool and CoT
  markers: single pretrained ids, no resize. Rejected by the maintainer: match the
  industry standard; models overload the standard tokens.
- **Keep `<|tool|>` and `<|A|>`**: project-private, rejected (fact 2).
- **Insert siblings after their parents** in the old schedule: rejected by
  The maintainer; new data trains at the end.
- **100% exact-match graduation with fewer evals**: rejected for a loss
  threshold, which is cheaper to measure and is what the grokking signal is.

## Acceptance criteria

- A formatter mode renders the same `Problem` as DSL-in-`<think>` without step
  numbers and a tool record as `<tool_call>`, both ending in `\boxed{}`; golden
  tests pin the bytes; the old formatter output is byte-identical when the mode
  is off.
  **Status 2026-09-27 (W-FMT): built.** `data.record_format.mode: think_boxed`
  (`core/record_format.py`, `ProblemFormatter(format_mode="think_boxed")`, tool
  rows re-rendered in `ToolRecordPool(record_format=...)`). Golden bytes in
  `tests/datasets/test_record_format_think.py`. Mode off: golden digests plus a
  comparison against `formatter.py` at 58a0a0d in
  `tests/datasets/test_record_format_identity.py`; one-off proof over 1,305
  stages x 20 seeds = 25,940 draws, formatter text and indices plus shard
  token ids and labels: 25,936 identical, 4 differ because HD-A edited the
  15.20 generator between the two captures (same spun problem, same bytes
  from both formatters).
- The tokenizer gains exactly the configured tokens; ids are in the manifest.
  **Status 2026-09-27 (W-FMT): built.** SmolLM2-135M gains `<think>` 49152,
  `</think>` 49153, `<tool_call>` 49154, `</tool_call>` 49155; EOS is the base
  `<|endoftext|>` id 0; pad is EOS (label -100). The trainer writes
  `<checkpoint_dir>/record_format_manifest.json` and the wandb config key
  `record_format_manifest`. New-row init is the code base convention, mean of
  the existing rows (`vocab/compact_extend.expand_vocab_tensor(init="mean")`,
  applied by `vocab/embedding_resize.resize_token_embeddings_mean`, tested on a
  tiny Llama). Not wired: the trainer has no pretrained HF model path yet, so
  no SmolLM2 checkpoint is resized and the Spec 02 §2.4 identity gate is not run.
  **Status 2026-09-27 (W-MODEL): wired, gated on a stand-in only.** Registry
  entry `hf_causal_lm` (`src/models/hf_causal_lm/`, config
  `configs/model/smollm2_135m.yaml`) loads a pinned revision from the local HF
  cache only, trains every parameter as fp32 masters (bf16 compute through the
  trainer's autocast; `trainer.gradient_dtype` is fp32), and grows the rows
  with `resize_token_embeddings_mean` (new rows = `new_row_scale` x mean).
  The trainer writes `<checkpoint_dir>/model_manifest.json` and wandb config
  key `model_manifest` (model id, revision, config and safetensors sha256,
  tokenizer file digests, record token ids, grown rows, init rule, trainable
  parameter count) and refuses to start unless `model.identity_gate_report`
  is a passed G-01 report of the same files, tokens, EOS, rows and scale.
  G-01 is `scripts/smollm2_identity_gate.py` (CPU, fp32, fixed threads) on
  the frozen 256-record probe `data/identity_gate/probe_v1.jsonl`.
  BLOCKER: the base `HuggingFaceTB/SmolLM2-135M` weights are not cached
  (snapshot 93efa2f0 has config and tokenizer files only; not on dgx-spark or
  the 3070 either); loading it fails loudly on the missing safetensors.
  Measured on the cached `SmolLM2-135M-Instruct` (12fd25f7, same tokenizer.json
  and architecture) as a stand-in, 2 threads: 51,308 probe positions,
  old-token logits bit-identical (0 mismatches), new-token mass mean
  1.116e-7 and max 8.343e-6 at scale 1.0, renormalization deviation 5.7e-14
  (fp64 algebra), 213 s. The base model's numbers are not measured.
- The answer span is found in `\boxed{}` by character offsets for the weighter
  and the grader, for both record kinds; the `<|A|>` path is unchanged with the
  mode off. **Status 2026-09-27 (W-FMT): built.** Per-token `answer_mask`
  through shards, pools, collation and `TrainingBatch`;
  `AnswerTokenWeighter(answer_span="offsets")`; `trainer.answer_weight` (DSL,
  5.0 declared) and `trainer.tool_answer_weight` (1.0) are config keys; gen_em
  reads the last balanced `\boxed{}` of gold and generation.
  **Status 2026-09-27 (W-MODEL): the other readers too.** `growth/math_eval.py`
  (offset answer mask, `<think>` free-run boundary, strict boxed gen_em),
  `ir/views.py` and `ir/eval_ladder.py` (`RecordFormat.render_dsl` /
  `dsl_prompt`), the RL parsers (`math_answer_v1` now uses the shared scanner,
  so nested braces parse; new strict `record_answer_v1`; RL run config key
  `record_format`), `SyntheticMathDataset` (same offsets rule as the shards,
  `synthetic.answer_span_mask`) and the ID-based `TokenWeighter` (record
  tokens as the structure class) take a bound format. Tag mode is
  byte-identical to HEAD 58a0a0d: golden digests captured from the HEAD
  modules in `tests/datasets/test_record_format_readers.py`. The trainer's
  eval and debug generation now run on CPU (`training/vram_probe.py`;
  `tests/training/test_cpu_eval_path.py` drives `train_olympiad.py` end to end
  on CPU through `hf_causal_lm`). The certified-holdout eval block has no
  `except Exception` any more: an eval error stops the run instead of being
  printed and skipped, because graduation reads that block (tested by an
  injected error; a mutant with the old handler exits 0). CPU smoke on the Instruct stand-in, 2
  threads, stage 2.3, batch 4, lr 1e-4, 6 steps: train loss 3.18 -> 1.15, eval
  loss 1.523 (step 3) -> 1.087 (step 6, different batch), gen_em 0/4 at both
  evals (all 4 hit the 96-token limit without a closed box).
- Two YAMLs compose: ideal (A, B, C) and practical (B only, no replay); the
  composer and the schedule tests cover every registered stage across the
  production configs, and the 2 failing coverage tests pass.
  **Status 2026-09-27 (W-SCHED): built.** `configs/curriculum/smollm2_staged_ideal.yaml`
  and `smollm2_staged_practical.yaml`, composed by
  `curriculum/phase_compose.py` through `hydra_runtime.build_run_config`
  (`stage1: null`; `training/phase_runtime.py` holds the phased rules).
  Phase A is the old schedule read from `old_schedule` (1,075 stages, its
  order, no copy of the fragment list). **2026-09-30 (R-11, S3-CO):** the
  ideal Phase A trains 33 digit-ladder bundles
  (`configs/runs/smollm2_r11_dsl_bundles.yaml`) in place of 83 per-substage
  stages: 1,025 stages; see
  `docs/specs/03-tool-program-compiler/stage-collapse-R11.md`. Phase B per band: `bundle.B.<b>.tool`
  (old stages with admitted training rows, tool rows only) then
  `bundle.B.<b>.siblings` (DSL and 50% tool rows), 80% new / 20% DSL replay of
  Phase A (practical: 100% new, no replay). Replay is a window, not all of
  Phase A: each Phase B stage replays its own `replay_stages` list of
  `replay_window: 64` Phase A stages, consecutive slices of one seeded
  permutation of Phase A cycled over the Phase B stages. The reason is the
  trainer's 128-shard cache: uniform replay over 1,075 stages would
  regenerate a 10k-row shard on most replay draws. Against the emitter pool
  every Phase A stage lands in 2-3 of the 43 windows, none in zero. The shard
  generation cost of a 64-stage window is not measured. Phase C: one bundle of all 1,255
  old and sibling stages. Against the emitter pool
  `/tmp/claude-1000/emt/full` (bands 2-71) the ideal composes 1,075 A + 43 B
  + 1 C stages; only 20 bands have tool rows. The production pool
  `data/tool_pool/smollm2_v2_2` is NOT built; composing without it raises
  FileNotFoundError with the admission command. Coverage:
  `phase_compose.production_coverage` (old schedule + the 5 sibling
  fragments, incl. HD-A and HD-B) owns every registered stage once; held
  78.12 and retired band 57 are the only exclusions. Measured mixture (6,400
  sampled records each, with replay windows): ideal tool stage 80.14% new
  (all tool rows) / 19.86% replay; sibling stage 80.36 / 19.64 (1,283 of
  5,143 new rows are tool rows; one member has no rows and trains DSL-only);
  practical 100 / 0; recovery 75.38% web.
- Loss graduation works per stage in the composed schedule, with a test that a
  stage above the threshold does not graduate and one below it does.
  **Status 2026-09-27 (W-SCHED): built.** Threshold per phase in the YAML
  (0.001 for A and B, `loss_window: 3`). The trainer used to feed loss mode the
  TRAINING-batch NLL (mixed with review rows); now `record_step` takes no loss
  and loss mode reads only `record_heldout_loss`: the token NLL
  (`training/heldout.py`) of `CurriculumSampler.get_heldout_batch`, i.e.
  fresh-seed DSL rows plus tool rows whose admission seed is a multiple of
  `tool_pool.holdout_modulus` (10; never drawn for training), at the stage's
  tool share, every `eval_every` steps, outside the evaluation try-block.
  Step cap: `timeout_steps: 20000`, `on_timeout: advance` marks the stage not
  graduated (tracker state, `<checkpoint_dir>/stage_outcomes.jsonl`, wandb
  `curriculum/not_graduated`) and moves on. CPU trainer smoke (tiny
  blueberry, think_boxed, fixture pool): 2.1 not graduated at its 4-step cap,
  `bundle.B.2.tool` scored on 8/8 held-out tool rows and graduated, ledger
  written. Side fix: backward lookback walked the stage registry and reviewed
  sibling stages the old run never schedules (at 10.1: 8.8-8.11, 9.10-9.17);
  it now keeps only stages the run schedules earlier.
- Phase C names a real web-text source and mixture ratio in the YAML.
  **Status 2026-09-27 (W-SCHED): named, NOT available.** The YAML names
  `fineweb_edu` at `data/pretrain_mix_smollm2/fineweb_edu` (SmolLM2 ids) at
  75% web / 25% generated data (the 25% replay knee of the 2026-07-02 d512
  NLP-forgetting sweep; not measured on SmolLM2). Missing: that shard. The
  repo's web text (`data/pretrain_mix/*`) holds StarCoder2 ids that decode to
  garbage under SmolLM2 while passing the vocab bound (both 49,152); the only
  builder (MORPH `scripts/pretokenize.py`) hard-codes `bigcode/starcoder2-7b`;
  fineweb-edu is not in the local HF cache. The data preflight now refuses a
  web shard whose `meta.json` tokenizer differs from the YAML's. Phase C ends
  on a declared 500M non-pad token budget, not a loss (see the YAML).

## Risks

- `\boxed{}` in replayed DSL records changes the answer surface the old
  grader expects; the comparator must read `\boxed{}`.
- Loss threshold measured on the training sample can graduate a memorized
  stage; the eval loss must come from held-out seeds.
- Resizing the embedding for new tokens starts them from an initialisation
  that must be recorded (mean of existing rows is the usual choice).
