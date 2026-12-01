# SnellOptimizer v1.1.1 Quick Start

## Working Configurations (Validated Jan 31, 2026)

### RECOMMENDED: trajectory mode (beats baseline)
```bash
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --snell-n-mode trajectory \
    --no-neural-memory \
    [your other args]
```

### ALSO GOOD: gradient mode
```bash
python src/train_olympiad.py \
    --snell-optimizer-v11 \
    --snell-n-mode gradient \
    --no-neural-memory \
    [your other args]
```

### NOT RECOMMENDED: learned mode (meta-learning broken)
The `--snell-n-mode learned` (default) doesn't adapt because the meta-objective lacks counterfactuals.

## How It Works

```
┌─────────────────────────────────────────────────────────┐
│              SnellOptimizer v1.1.1 Hybrid               │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. COMPUTE n (refractive index):                       │
│     trajectory: n = 1 + scale * |d²L/dt²|              │
│     gradient:   n = 1 + scale * log(||∇f|| + 1)        │
│                                                         │
│  2. SNELL DIRECTION BLENDING:                           │
│     dn/dt > 0 → entering dense region → follow gradient │
│     dn/dt < 0 → entering sparse region → follow momentum│
│     blended = grad_weight * g + mom_weight * v          │
│                                                         │
│  3. ADAMW MAGNITUDE:                                    │
│     Rescale blended to ||g||                            │
│     AdamW applies variance normalization                │
│     effective_lr = base_lr * (1/n)                      │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Results (stages 2a→2j)

| Mode | eval/loss @ 2k | lr_mult growth | Status |
|------|----------------|----------------|--------|
| trajectory | ~0.007 | Growing | **BEST** |
| gradient | ~0.007 | Growing | Good |
| baseline AdamW | ~0.011 | N/A | Baseline |
| learned | varies | Stuck | Broken |

## Key Files

```
src/titans_core/opt/snell_optimizer_v11.py  # Main optimizer
src/titans_core/opt/snell_components/       # Physics components
```

## Future Work

1. **AlignmentDiagnostic**: Validate TrustOptimizer hypothesis (per-param gradient stability)
2. **REINFORCE meta-objective**: Add exploration for learned mode
3. **Per-parameter n**: Current is per-group, finer granularity may help
