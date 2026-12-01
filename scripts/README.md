# scripts/ index

Every tracked `.py` file under `scripts/`, what it does, and what it reads or
writes. Descriptions come from each file's own module docstring or argparse
help, not from the filename.

**"Hand-run"** marks a script that no doc, config, test or other module
references by name. That is not a defect in itself: a one-off analysis or
audit tool is meant to be run by hand, the same way `src/grow_seed_nlp.py`
is. Checked with `git grep -l <basename> -- . ':!scripts/**'`; 19 scripts
have zero hits. Do not delete a hand-run script without independently
confirming there is no remaining use for it — a script with no referrer can
still be the only tool that does its job.

## Audits (curriculum / trace quality)

| Script | What it does | Hand-run |
|---|---|---|
| `audit_answer_collision.py` | Same-question -> different-answer scan, drawn the same way training draws instances. | |
| `audit_answer_shape.py` | Census the shape of every stage's answer (numeric/string/set/...) and what a shape audit can measure. | yes |
| `audit_breadth_ops.py` | Adversarial anti-poison audit of the stage 71-84 breadth `verified_goal` ops. | yes |
| `audit_canned_instances.py` | Checks whether generators actually generate, or replay a fixed pool of canned instances. | |
| `audit_cheap_solver.py` | Tests whether a trivial strategy scores on a stage — a decisive copyability/guessability test. | |
| `audit_compact_vocab.py` | Audits generated curriculum text against a compact vocab map for out-of-map tokens. | yes |
| `audit_curriculum_certification.py` | Runs the fail-closed certification coverage gate for a Hydra schedule (`--config-name`, `--config-dir configs`, `--seeds-per-type`). | yes |
| `audit_generator_repetition.py` | Read-only Hydra entry point for the generator-repetition (duplicate-line) audit. | |
| `audit_magic_steps.py` | Detects magic jumps and notation splits (skipped-computation trace lines) in generated traces. | |
| `audit_shape_coverage.py` | Diffs GSM8K's DAG problem shapes against the shapes our IR-native word-problem generators already emit. | |
| `audit_token_budget.py` | Measures every stage against the 512-token ceiling and reports which stages truncate. | |
| `audit_trace_diversity.py` | Audits effective trace diversity (distinct trace bodies per generator) for curriculum generators. | |
| `audit_trace_metadata.py` | Finds generator / pipeline / certification metadata that leaked into visible reasoning traces. | |
| `audit_trace_quality.py` | Consolidated trace-quality audit over the `generated_samples/dsl_rewrite` dump (ceremony, leak, guessability, redundancy). | |
| `audit_trace_shape.py` | Checks whether the trace SHAPE (not just the answer) is a deterministic function of the question. | |
| `audit_trace_snr.py` | SNR / near-single-trace diversity audit for the proof band (stages 24-27). | |
| `certify_stage_samples.py` | Anti-poison certification gate: runs a stage's or generator's samples through the certification oracle and requires a minimum level (`--expect C2`, `--exact`, `--n` samples). | |
| `list_changed_stages.py` | Reports which curriculum substages a commit range actually changes the DATA of (`--base`, `--head`, `--draws`). | |

## Equivalence (golden-hash manifests)

| Script | What it does | Hand-run |
|---|---|---|
| `equivalence/compare_manifests.py` | Diffs two equivalence manifests and fails loudly on any difference. | |
| `equivalence/curriculum_manifest.py` | Builds a golden-hash manifest of the curriculum definition itself: stage graph and mixing config. | |
| `equivalence/data_manifest.py` | Builds a golden-hash manifest of generated curriculum data. | |
| `equivalence/model_probe.py` | Loads a MORPH seed checkpoint and hashes its weights and its logits, for bit-exactness checks across a refactor. | |

## Profiling

| Script | What it does | Hand-run |
|---|---|---|
| `profiling/attach_profiler.py` | Non-invasive profiler that attaches to a running training process (`/proc` + `nvidia-smi` + py-spy) without restarting it. | |

## Data building (curriculum / shards / IR)

| Script | What it does | Hand-run |
|---|---|---|
| `build_formal_artifact.py` | Builds or verifies offline formal-certification artifacts. | |
| `build_stage1_counterfactuals.py` | Builds and certifies deterministic GSM8K value-counterfactual IR records. | |
| `build_stage1_formal_preview.py` | Hydra-owned build of the balanced, certified Stage 1 formal-replay corpus. | yes |
| `build_stage1_paraphrases.py` | Teacher-renders GSM8K paraphrases with explicit non-oracle admission metadata (marks what was not independently verified). | |
| `build_vocab_map.py` | Builds the compact vocabulary map for the masked-vocabulary subsystem; writes to `data/vocab_map/v1` by default (`--out`, `--tokenizer`, `--samples-per-stage`). | |
| `compose_certified_ir.py` | Hydra-configured, fail-closed composition of certified IR JSONL artifacts into one corpus. | yes |
| `convert_gsm8k_to_ir.py` | Materializes GSM8K into certified typed IR; writes JSONL under `--out` (default `data/ir/gsm8k`). | |
| `export_ir_views_shards.py` | Exports certified typed-IR paired views (word-problem or GSM8K source) as MORPH pretokenized shards (`--source`, `--n-records`, required `--out`). | |
| `export_morph_shards.py` | Exports olympiad curriculum problems as MORPH pretokenized shards (`--stages`, `--docs-per-substage`, `--out`, `--tokenizer`). | |
| `extend_compact_vocab.py` | Appends controlled prompt wording to an existing compact vocab map. | yes |
| `generate_stage_glossary.py` | Generates the stage glossary manifest and per-substage sample docs (`--samples`, `--parent`, `--all`). | |
| `materialize_react.py` | One-off: downloads StrategyQA, QASC and GSM8K-train from Hugging Face and dumps them as JSONL under `data/react_sources/` for the ReAct bridge. No module docstring; no argparse — edit the constants at the top to change source/output. | |
| `seal_pretokenized_shards.py` | Hydra entry point (`configs/data_build/seal_stage1_shards`) that SHA-256-hashes and seals every artifact (`tokens.u16.bin`, `doc_offsets.i64.npy`, `doc_lens.i32.npy`) in the configured Stage 1 shard inventory. | |

## Certification / correctness gates (non-audit)

| Script | What it does | Hand-run |
|---|---|---|
| `generate_golden_refs.py` | Generates golden reference test data used to check generator refactors don't change output. | |
| `repair_tracker_start_steps.py` | Disarms completion timeouts that a buggy rollback primed to fire immediately on entry (`--checkpoint`, `--curriculum`, `--stamped-at`, `--apply`). | |
| `rollback_curriculum_stage.py` | Rolls a training checkpoint back to an earlier curriculum stage (`--checkpoint`, `--to-stage`, `--curriculum`, `--apply`). | |
| `promote_stage1_checkpoint.py` | Copies a partial Stage 1 checkpoint and marks its token-budget tracker complete (`--input`, `--output`). | |

## Evaluation

| Script | What it does | Hand-run |
|---|---|---|
| `eval_configs/d512_math_seed.py` | Eager-eval config for the nested d512 Stage-1/full-curriculum seed; imported by `eval_math_checkpoint.py`. | |
| `eval_configs/d512_math_seed_4pre.py` | Eager-eval config for the four-prelude MORPH Olympiad seed variant. | |
| `eval_configs/d768_prelude_seed.py` | Eval config for the d768 prelude-only Olympiad seed, matching the forgetting-run model and quant stack; exports `target_config()` and `apply_quant()`. | |
| `eval_general_benchmarks.py` | General-capability benchmarks for d512 MORPH-Math checkpoints: GSM8K (generative, final-number exact match) and ARC-Challenge/Easy (multiple choice by log-likelihood). | |
| `eval_gsm8k_native_batched.py` | Batched native GSM8K benchmark for the d512 MORPH model. | yes |
| `eval_ir_ladder.py` | Hydra/W&B evaluation of the semantic-IR oracle-prefix ladder. | |
| `eval_math_checkpoint.py` | Evaluates a MORPH checkpoint's math ability on an olympiad eval holdout; the main eval driver most `eval_configs/*` scripts plug into. | |
| `run_stage1_milestone_eval.py` | Runs the locked Stage-1 transition eval suites sequentially for one checkpoint. | |
| `gsm8k_dsl_probe.py` | Probes whether the model does better on GSM8K when prompted in its own trace DSL (`<\|S\|>` scratchpad trigger) vs. an English few-shot prompt. | yes |
| `bench_symbolic_engine.py` | Benchmarks the symbolic derivation engine against the generator envelope (throughput/coverage check, not a correctness gate). | |

## Migration

| Script | What it does | Hand-run |
|---|---|---|
| `migrate_checkpoint_trainer_config.py` | Migrates a pre-Spec-01 training checkpoint's pickled trainer config to the current teacher-forcing trainer; writes a `.migrated.pt` beside the original. | |

## RL

| Script | What it does | Hand-run |
|---|---|---|
| `rl_gsm8k_batched.py` | Fast batched GRPO training loop for GSM8K on the d512 MORPH model. | |
| `rl_gsm8k_train.py` | GRPO RL on GSM8K for the d512 MORPH model, using the `olympiad_data.rl` library directly (the reference rollout/parser/gate implementation `rl_probe_responses.py` imports from). | |
| `rl_probe_responses.py` | Inspects what the RL policy actually sees and emits for N curriculum problems, importing the exact rollout runtime, parser and gate logic from `rl_gsm8k_train.py` (no drift): prints the literal decoded prompt plus greedy and temperature-sampled responses. | yes |

## Ops / infra

| Script | What it does | Hand-run |
|---|---|---|
| `backup_and_prune_daemon.py` | Continuous checkpoint rsync backup to remote storage with local pruning of older checkpoints. | |

## SFT (extract-then-reason pilot)

| Script | What it does | Hand-run |
|---|---|---|
| `gen_extract_reason_sft.py` | Generates ~100 extract-then-reason SFT samples from GSM8K-train in the model's symbolic proof-state DSL; arithmetic comes from GSM8K's own `<<expr=result>>` calculator annotations, never hand-computed, and every sample is verified `final == #### gold`. | yes |
| `sft_extract_reason.py` | Tiny response-masked SFT run on the ~100 extract-then-reason DSL samples `gen_extract_reason_sft.py` produced. | yes |
| `verify_extract_reason_sft.py` | Verifies the extract-then-reason SFT samples: every `check:` line evaluates to the answer, every solve line's last value equals the answer, and the full prompt+completion tokenizes within `max_seq_len`. Fails loudly with the offending samples. | yes |
| `diag_sft.py` | Diagnostic: loads a checkpoint, runs inference on a fixed set of diverse prompts, and prints load-checkpoint remap stats plus raw first-token ids and decoded text per prompt (catches save/load round-trip bugs and immediate-EOS). | yes |

## Analysis (autocatalytic-entropy investigation, wandb-driven)

| Script | What it does | Hand-run |
|---|---|---|
| `analysis/analyze_autocatalytic_batch.py` | Batch analysis of autocatalytic entropy reduction across multiple wandb runs. | |
| `analysis/analyze_autocatalytic_entropy.py` | Analyzes wandb training metrics to test the autocatalytic entropy reduction hypothesis on one run. | |
| `analysis/extract_wandb_data.py` | Extracts metrics directly from a wandb run's local SQLite database (no network call). | |
| `analysis/focused_analysis.py` | Focused analysis on the early grokking phase, where entropy reduction is most active. | yes |
| `analysis/parse_output_log.py` | Parses metrics out of a wandb `output.log` text file, for runs where the SQLite db isn't available. | |

## One-offs

| Script | What it does | Hand-run |
|---|---|---|
| `materialize_react.py` | See Data building above — listed there since it writes curriculum-adjacent data. | |

Notes:
- "Hand-run" is based on `git grep` over the repo excluding `scripts/` itself; a
  script can still be referenced only from outside this repo (a shell alias,
  another project, a person's memory of the command) and this check cannot see
  that.
- Descriptions were not independently re-verified by executing every script
  (several require GPU, wandb credentials, or external HF datasets not
  available in this pass) — they are read from each script's own docstring or
  `--help` argument definitions, which is what the task asked for, not from
  running them end-to-end.
