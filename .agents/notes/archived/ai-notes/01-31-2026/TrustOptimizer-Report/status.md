# TrustOptimizer v1.3 Status Report
## Date: January 31, 2026

---

## UPDATE: v1.3 with 2D Activity×Alignment Framework

Based on the maintainer's insight, implemented a 2D classification:

| Quadrant | Activity | Alignment | Trust | Behavior |
|----------|----------|-----------|-------|----------|
| **CORE** | High | High | 0.9-1.0 | Let it run (high lr) |
| **SEARCHING** | High | Low | 0.4-0.6 | Be careful (medium lr) |
| **CONVERGED** | Low | High | 0.1-0.3 | Don't disturb (low lr) |
| **IRRELEVANT** | Low | Low | 0.05-0.2 | Don't recruit (low lr) |

This fixes the "inverted hypothesis" issue - we now consider BOTH activity AND alignment together.

**Test run:** `trust-v1.3-2d-quadrant` on WandB - converging well, LR adapting.

---

## Previous: v1.2 Status (Overnight Work)

---

## Executive Summary

**Implemented TrustOptimizer v1.2**, but the **AlignmentDiagnostic revealed the hypothesis is INVERTED** from what we expected. Training works, but we may want to reconsider the physics.

---

## AlignmentDiagnostic Results

### Run 1: k=1% (original)
- **Verdict:** 19/112 reports supported (17%)
- Only 1 parameter was frequently active (sample size too small)
- Hypothesis: WEAK SUPPORT (but limited statistics)

### Run 2: k=10%
- **Verdict:** 0/48 reports supported (0%)
- **Gap is NEGATIVE:** -0.27
- Frequent active params: mean alignment ~0.29
- Rarely active params: mean alignment ~0.57

**Key Finding:** The hypothesis is **INVERTED**!
- Parameters with HIGH gradients have LESS stable direction (~0.29)
- Parameters with LOW gradients have MORE stable direction (~0.57)

### Interpretation
This makes sense when you think about it:
- **Low-gradient params** are "done learning" → stable direction
- **High-gradient params** are "actively learning" → changing direction

---

## TrustOptimizer Implementation

### Status: ✅ WORKING

### Files Created/Modified
- `src/titans_core/opt/trust_optimizer.py` - NEW
- `src/titans_core/opt/__init__.py` - Added TrustOptimizer export
- `src/train_olympiad.py` - Added CLI args and integration
- Synced to `src/models/titans_core/opt/`

### CLI Usage
```bash
python src/train_olympiad.py \
    --trust-optimizer \
    --trust-min-lr 0.3 \
    --trust-max-lr 2.0 \
    --trust-warmup-steps 100 \
    --no-neural-memory \
    [your other args]
```

### Test Run Results
- **Training converges:** Loss → 0 ✓
- **Trust adapts:** LR ~5.1e-04 (base=3e-4 × ~1.7 lr_mult) ✓
- **Throughput:** ~900+ samples/s (50% faster than Snell ~600)
- **Minor issue:** Fixed missing `set_accuracy_reward` method

---

## The Physics Problem

Current TrustOptimizer logic:
- High alignment → High trust → High lr_mult (faster updates)
- Low alignment → Low trust → Low lr_mult (slower updates)

Given the inverted finding:
- **Rarely active params** (low gradient) → high alignment → high lr_mult
- **Frequently active params** (high gradient) → low alignment → low lr_mult

This means we're giving:
- Higher LR to params that are "done learning" (low gradient anyway, so minimal effect)
- Lower LR to params that are "actively learning" (may slow convergence)

### Options to Consider
1. **Keep as-is:** It still converges. The effect may be minor.
2. **Invert the logic:** Low alignment → high lr_mult (boost exploring params)
3. **Use gradient magnitude directly:** Higher gradient → higher lr_mult (simpler)

---

## Files Reference

```
src/titans_core/opt/
├── trust_optimizer.py         # NEW - TrustOptimizer v1.2
├── snell_optimizer_v11.py     # Fixed: added get_last_step_info()
├── snell_components/
│   └── alignment_diagnostic.py # Used to validate hypothesis
└── __init__.py                # Updated exports
```

---

## Next Steps (Your Decision)

1. **Review the inverted hypothesis** - Should we flip the trust logic?
2. **Compare TrustOptimizer vs Snell trajectory** - Which performs better?
3. **Consider simpler alternatives** - Maybe just gradient-magnitude-based lr_mult?

---

## Quick Test Command

```bash
python src/train_olympiad.py \
    --config configs/olympiad_120m.yaml \
    --fr-seq-len 64 --model blueberry --batch-size 64 \
    --max-seq-len 200 --start-stage 2a --end-stage 2c \
    --difficulty 1.0 --sample-every 400 --aime-magnitude \
    --eval-every 400 --wandb-project snell-experiments \
    --no-professor-forcing --no-lookback 1 \
    --answer-weight 15.0 --sharp-logits \
    --wandb-run-name trust-optimizer-test \
    --trust-optimizer --no-neural-memory
```

---

## Summary

| Aspect | Status |
|--------|--------|
| AlignmentDiagnostic | ✅ Ran, **inverted hypothesis found** |
| TrustOptimizer | ✅ Implemented and working |
| Training convergence | ✅ Works |
| Throughput | ✅ 50% faster than Snell |
| Hypothesis validity | ⚠️ Inverted - may need logic flip |

