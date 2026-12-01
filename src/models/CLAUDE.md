# models/

Registry families (`ModelRegistry.create(name, ...)`): `blueberry`, `morph_seed`, `hf_causal_lm`. The trainer
passes every family the same generic kwargs (d_model, n_heads, ...) plus the family's own fields
(`train_olympiad._model_family_kwargs`).

## hf_causal_lm (`hf_causal_lm/`, Spec 02 §7.1)

- `wrapper.create_hf_causal_lm` loads a pretrained `AutoModelForCausalLM` from the LOCAL HF cache or a local
  directory (`source_manifest.resolve_source`, `local_files_only`; nothing downloads). A hub id needs `hf_revision`
  pinned to a 40-hex commit. A snapshot without `*.safetensors` raises (the base SmolLM2-135M weights were
  downloaded into the cache on 2026-09-30: `hf download HuggingFaceTB/SmolLM2-135M --revision <hf_revision>`).
- Weights are fp32 masters (the trainer's `gradient_dtype: fp32`; the upcast of the bf16 checkpoint is exact);
  bf16 compute comes from the trainer's autocast. Every parameter trains; a frozen one raises.
- The vocabulary grows to `vocab_size` (tokenizer + record tokens) through
  `vocab.embedding_resize.resize_token_embeddings_mean` (new rows = `new_row_scale` x mean of the old rows).
- The HF module is `wrapper.hf_model`, not `.model`: the trainer's debug generation treats a `.model` whose
  forward takes `use_cache` as blueberry's inner model and unpacks a `(logits, kv)` tuple.
- `identity_gate.py` is Spec 02 §2.4 (G-01): old-token logits bit-identical on CPU fp32 at a fixed thread count,
  new-token probability mass mean <= 1e-3 and max <= 1e-2 (rows scaled toward zero until it passes), the
  renormalization identity checked in fp64. `scripts/smollm2_identity_gate.py` runs it on the frozen probe
  `data/identity_gate/probe_v1.jsonl` (built by `scripts/build_identity_gate_probe.py`) and writes
  `identity_gate_report.json` plus the step-zero model. The trainer refuses an `hf_causal_lm` run unless
  `model.identity_gate_report` names a passed report of the same files, tokens, EOS id, rows and scale
  (`check_gate_binding`); the bound manifest goes to `<checkpoint_dir>/model_manifest.json` and wandb config
  key `model_manifest`.
- `right_padding_inert` (property): True when the loaded `model_type` is in `PADDING_INERT_MODEL_TYPES`
  (`llama`), each type proven by a padding-causality test (tiny model with a bidirectional-mask control in
  `test_hf_causal_lm.py`; the real SmolLM2-135M in `test_hf_padding_real.py`, fp32). It sends the trainer's
  greedy eval to the padded canvas (`train_olympiad._greedy_generate_prompts`). The MORPH wrapper has the same
  property (True, `test_morph_seed.py::TestPadding`). A model without it generates on the per-length KV path.
- Config: `configs/model/smollm2_135m.yaml` (data block: `configs/data/smollm2_think_boxed.yaml`). Needs
  `data.record_format.mode: think_boxed`.
- Tests: `tests/models/test_hf_causal_lm.py` (tiny saved Llama), `tests/training/test_cpu_eval_path.py`
  (the trainer on CPU end to end).
