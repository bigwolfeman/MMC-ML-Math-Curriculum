# Neural Memory Hyperparameters

## Optimal Configuration (Validated 2026-02-08)

These hyperparameters have been **proven stable** through extensive ablation testing, including survival through the critical stage 2.12.3 transition (4×3 digit multiplication) that previously caused collapse.

### Recommended Settings

```yaml
# In config YAML:
memory_alpha_min: 0.001
memory_alpha_max: 0.03      # Key parameter - DO NOT increase above 0.05
memory_surprise_scale: 3.0
memory_eta_fixed: 0.95
```

```bash
# CLI flags:
--memory-alpha-min 0.001 \
--memory-alpha-max 0.03 \
--memory-surprise-scale 3.0 \
--memory-eta-fixed 0.95
```

### What These Parameters Control

**`memory_alpha_min`** (default: 0.001)
- Minimum forgetting rate when memory predictions are accurate
- Lower values = more retention of useful patterns
- Typical range: 0.0001 - 0.01

**`memory_alpha_max`** (default: 0.03) ⚠️ **CRITICAL**
- Maximum forgetting rate when memory predictions are poor (high surprise)
- **This is the most important parameter for stability**
- Too high (>0.05): Destroys foundational patterns during difficulty transitions → collapse
- Too low (<0.02): May accumulate stale patterns, slower adaptation
- **Validated stable range: 0.03 - 0.05**

**`memory_surprise_scale`** (default: 3.0)
- Sensitivity to prediction errors (surprise signal)
- Higher = more aggressive response to surprises
- Typical range: 2.0 - 4.0

**`memory_eta_fixed`** (default: 0.95)
- Momentum decay rate for neural memory updates
- Higher = more momentum preservation
- Typical range: 0.9 - 0.95

---

## Background: Why These Values?

### The Problem
Original parameters (`alpha_max=0.1, surprise_scale=5.0`) caused **catastrophic collapse** at curriculum difficulty transitions:
- Training was perfect through easy stages
- At stage 2.12.3 (4×3 digit multiplication), accuracy dropped 100% → 0%
- Model output became gibberish

### Root Cause
During difficulty transitions:
1. Memory prediction error (surprise) spikes
2. Alpha approaches `alpha_max` (was 0.1)
3. 10% forgetting rate per batch
4. Foundational patterns (basic arithmetic) get flushed
5. Backbone loses ability to perform simple operations
6. **Irreversible collapse**

### The Solution
**Reduce forgetting rate** to preserve foundational knowledge:
- `alpha_max = 0.03` (3.3x reduction)
- `surprise_scale = 3.0` (1.67x reduction)
- Still adapts to new difficulty (surprise-modulated)
- But doesn't destroy core learned patterns

### Validation
Experiment A1 (2026-02-08):
- Ran 18,000 steps (130k → 148k) in 54 minutes
- **Survived stage 2.12.3** with 100% accuracy
- Final loss: ~0.0001 (stable)
- Proper step-by-step reasoning maintained
- Zero gibberish or degeneration

---

## Usage Examples

### Training from Scratch
```bash
python src/train_olympiad.py \
  --config configs/olympiad_120m.yaml \
  --model titanmac \
  --memory-alpha-max 0.03 \
  --memory-surprise-scale 3.0
```

### Resuming from Checkpoint
```bash
python src/train_olympiad.py \
  --resume checkpoints/step_130000.pt \
  --memory-alpha-max 0.03 \
  --memory-surprise-scale 3.0
```

### In Config File
```yaml
# configs/olympiad_120m.yaml
memory_alpha_min: 0.001
memory_alpha_max: 0.03
memory_surprise_scale: 3.0
memory_eta_fixed: 0.95
```

---

## Troubleshooting

### Symptom: Loss spikes during stage transitions
**Likely cause**: `alpha_max` too high
**Solution**: Reduce to 0.03 or lower

### Symptom: Slow adaptation to new difficulty
**Likely cause**: `alpha_max` too low
**Solution**: Increase to 0.05 (but no higher!)

### Symptom: Gibberish outputs after graduation
**Likely cause**: Excessive forgetting destroying foundational patterns
**Solution**: Check `alpha_max` ≤ 0.03 and `surprise_scale` ≤ 3.0

### Symptom: Memory not forgetting stale patterns
**Likely cause**: `surprise_scale` too low
**Solution**: Increase to 3.0-4.0

---

## Testing New Hyperparameters

If you need to test different hyperparameters:

1. **Start from a stable checkpoint** (e.g., `step_130000.pt`)
2. **Test through a known difficult transition** (e.g., stage 2.12.3)
3. **Monitor for**:
   - Loss stability (should stay ~1e-4 to 1e-7)
   - Accuracy through transitions (should maintain >90%)
   - Output coherence (no gibberish)
4. **Run for at least 2-3 stage graduations** to verify stability

### Quick Validation Test
```bash
python src/train_olympiad.py \
  --resume checkpoints/step_130000.pt \
  --start-stage 2.12.1 \
  --end-stage 2.13 \
  --max-steps 145000 \
  --memory-alpha-max <TEST_VALUE> \
  --sample-every 400 \
  --eval-every 400
```

Expected: Clean progression through 2.12.1 → 2.12.2 → 2.12.3 with stable loss.

---

## References

- **Detailed ablation results**: `Ai-notes/02-08-2026/Surprise-Forgetting-Ablation/Ablation-Results.md`
- **Implementation**: `src/titans_core/memory/neural_memory.py` (`_compute_surprise_alpha` method)
- **Configuration**: `src/titans_core/config.py` (TitanMACConfig class)
- **CLI integration**: `src/train_olympiad.py` (argument parser)
- **WandB run**: https://wandb.ai/<entity>/neural-mem-ablation/runs/6sw1aijw

---

**Last Updated**: 2026-02-08
**Status**: ✅ Production-ready, validated through stage 2.12.3
