# runs/

- `schema.py`: `RunConfig`/`StageSpec`/`CompletionCriteria`. `StageSpec.phase`
  and `StageSpec.mix` (`StageMix`: new/replay/web shares, tool fraction, the
  stage's own `replay_stages` list, optional `member_groups`) are how a phased
  schedule tells the sampler what a stage's batches hold; `member_groups` must
  partition the stage's members. `RunConfig` refuses a replay stage that
  no earlier stage samples. A stage without a mix trains exactly as before.
- `RunConfig.slice_stages` records the dropped head's real stages in
  `trained_before`; replay validation and `lookback_positions` treat them as
  scheduled before the first stage, so a sliced Phase B still composes.
- Loss graduation (`mode: loss`) reads ONLY held-out losses:
  `CompletionTracker.record_heldout_loss`, fed by the trainer's held-out block
  (`training/heldout.py` scoring `CurriculumSampler.get_heldout_batch`).
  `record_step` takes no loss; the training batch mixes in review rows and a
  memorised stream reaches any threshold. `loss_window` = held-out evals
  averaged.
- `on_timeout`: `stop` (default, the old behaviour: raise) or `advance` (mark
  not graduated, append `<checkpoint_dir>/stage_outcomes.jsonl` via
  `outcomes.py`, log wandb `curriculum/not_graduated`, next stage).
- `executor.tracker_for_criteria` is the one criteria -> tracker mapping; the
  trainer's `create_completion_trackers` calls it.
- `RunConfig.lookback_positions()` limits backward lookback to stages the run
  schedules before the current one (the registry walk alone reviewed sibling
  stages the old run never trains).
