# training/

- Tool-channel eval (Spec 02 §8.1, C-13; Spec 03 T-211): `tool_eval.py` picks the held-out Python rows
  (`heldout_tool_eval_set`: first `tool_eval_rows_per_stage` per eval member, prompt = the row's ids before
  `label_start`, the tokens training does not supervise), scores generations (`score_tool_generations`) and
  builds the `tool/...` wandb keys (`tool_eval_metrics`: exec/pred/answer acc, malformed, eval_rows,
  truncated, skipped_lean, `parse_fail/<code>` per `PARSE_FAIL_CODES` (Spec 02 §3.4 in the §3.1 shape,
  first match of channel_mismatch, no_answer, malformed_call, wrong_tool, special_in_body; they sum to
  malformed); overall and `tool/stage_<id>/`). `train_olympiad.run_tool_eval_window` does the
  greedy generation through the trainer's existing generators (`_greedy_generate_prompts`: the padded
  canvas for a model whose `right_padding_inert` is True (MORPH seed; HF causal LM of a type in
  `hf_causal_lm.wrapper.PADDING_INERT_MODEL_TYPES`), else `_per_length_greedy_generate` on equal-length
  groups). The canvas runs the training forward (bf16 under autocast); in fp32 it equals the KV path
  token for token (`tests/training/test_hf_canvas_generation.py`). One `PyExecutor`
  per run, made before the training `try` and closed in its `finally`. Logged only, never a graduation
  input; no try/except around it. Lean rows are counted as skipped until ruling R-1, so every scored row is Python and a generated Lean call scores 0 as `wrong_tool`. Keys: `tool_eval_*`
  in `configs/trainer/seed_bf16.yaml`. Tests: `tests/training/test_tool_eval_window.py` (replay models,
  real executor, fixture pool `tests/training/fixtures/tool_pool_2a`), `test_tool_eval_trainer.py`
  (the trainer end to end on CPU), `test_tool_parse_fail.py` (every code on broken real rows).
