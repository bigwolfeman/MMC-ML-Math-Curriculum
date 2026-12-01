# Overnight Experiment: Stage 2 Overfit Comparison

## Goal
Compare TitanMAC vs Blueberry overfitting on stages 2a-2i (checkpoint at 2f).

## Session Config
- **Heartbeat file**: `/tmp/claude_heartbeat`
- **Timeout**: 2 hours (7200 seconds)
- **Max time per model**: 4 hours
- **VLT thread**: `overnight-stage2-overfit`
- **Wandb project**: `olympiad-stage2-overfit`

## Run Order
1. **Blueberry first** (baseline we know works)
2. **TitanMAC second** (what we're testing)

## Commands

### Blueberry Run
```bash
python src/train_olympiad.py --config configs/olympiad_120m.yaml \
  --fr-seq-len 64 --model blueberry --batch-size 128 --max-seq-len 128 \
  --no-preview --start-stage 2a --difficulty 1.0 --sample-every 400 \
  --aime-magnitude --eval-every 400 --wandb-project olympiad-stage2-overfit \
  --no-professor-forcing --no-lookback 1 --answer-weight 15.0 \
  --sharp-logits --focal-gamma 2.0 --margin 1.0 --deep-nested \
  --wandb-name "blueberry-stage2-overfit"
```

### TitanMAC Run
```bash
python src/train_olympiad.py --config configs/olympiad_120m.yaml \
  --fr-seq-len 64 --model titanmac --batch-size 128 --max-seq-len 128 \
  --no-preview --start-stage 2a --difficulty 1.0 --sample-every 400 \
  --aime-magnitude --eval-every 400 --wandb-project olympiad-stage2-overfit \
  --no-professor-forcing --no-lookback 1 --answer-weight 15.0 \
  --sharp-logits --focal-gamma 2.0 --margin 1.0 --deep-nested \
  --wandb-name "titanmac-stage2-overfit"
```

## Checkpointing Strategy
1. Save checkpoint when graduating from 2f
2. Continue to 2i if time permits (< 4h elapsed)
3. Use `--resume-from` if restarting mid-run

## Heartbeat Protocol
Claude must touch `/tmp/claude_heartbeat` every 10-15 minutes.

```bash
# Touch heartbeat
touch /tmp/claude_heartbeat
```

If heartbeat is stale for 2 hours, watchdog spawns new Claude session with:
```bash
claude --resume -p "Read <repo>/OVERNIGHT_EXPERIMENT.md and continue the experiment. Check vlt thread read overnight-stage2-overfit for current state."
```

## VLT Logging
```bash
# Initialize
vlt thread new overnight-stage2-overfit "Stage 2 overfit comparison: Blueberry vs TitanMAC"

# Log progress
vlt thread push overnight-stage2-overfit "START: Blueberry run"
vlt thread push overnight-stage2-overfit "MILESTONE: Graduated 2a -> 2b"
vlt thread push overnight-stage2-overfit "CHECKPOINT: Reached 2f, saving model"
vlt thread push overnight-stage2-overfit "COMPLETE: Blueberry finished, switching to TitanMAC"
```

## Monitoring via Playwright
- Playwright browser left open on wandb
- Subagents can check graphs periodically
- Look for: loss curves, AIME accuracy, graduation events

## Success Criteria
1. Both models reach at least stage 2f
2. Checkpoints saved at 2f for both
3. If time: both reach 2i
4. Wandb logs complete for comparison

## Failure Recovery
If stuck:
1. Check wandb for last metrics
2. Check `vlt thread read overnight-stage2-overfit` for last state
3. Resume from last checkpoint if available
4. Log issue and continue

## Current State
- [ ] Blueberry: Not started
- [ ] TitanMAC: Not started
- Playwright: Needs login to wandb

## Notes
- TitanMAC config has `use_block_sparse: false` (using WindowedAttention)
- TitanMAC config has `n_persistent: 0` (persistent tokens disabled)
- New graduation logic: 4 consecutive evals with 100% AIME accuracy AND eval_loss < 0.1
