# Neural Memory A/B Test Plan

## Background

Based on analysis of:
- **Titans paper** (arxiv 2501.00663): Test-time learning via gradient descent on MLP weights
- **DeepSeek Engram paper** (arxiv 2601.07372): O(1) N-gram lookup at specific layers (2, 15)

Current implementation uses Titans-style memory but has train/eval gap issues.

## Experiment Matrix

### Phase 1: Variant Comparison (Current Architecture)

| Exp | Variant | Description | Command |
|-----|---------|-------------|---------|
| 1A | Baseline | No neural memory | `--no-neural-memory` |
| 1B | MAC | Memory as Context (prepend tokens) | `--titans-variant MAC` |
| 1C | MAG | Memory as Gate (gate attention output) | `--titans-variant MAG` |
| 1D | MAL | Memory as Layer (replace odd layers) | `--titans-variant MAL` |

**Metrics**: train_loss, eval_loss, aime_accuracy @ steps 500, 1000, 2000, 4000

### Phase 2: Layer-Specific Memory (Engram-Inspired)

Implement `--memory-layers` flag to specify which layers get memory injection.

| Exp | Config | Rationale |
|-----|--------|-----------|
| 2A | Layer 2 only | Engram finding: early layer relief |
| 2B | Layer 2, 8 | Early + middle |
| 2C | Layer 2, 15 | Engram exact config (scaled to 16 layers) |
| 2D | Layer 8 only | Middle layer only |

### Phase 3: Memory Learning Rate Ablation

| Exp | theta_lr | Hypothesis |
|-----|----------|------------|
| 3A | 0.001 | Slower learning, more stable |
| 3B | 0.01 | Current default |
| 3C | 0.1 | Faster learning, potentially unstable |
| 3D | 0.0 | No test-time updates (static memory like Engram) |

### Phase 4: Hybrid Approaches

| Exp | Config | Description |
|-----|--------|-------------|
| 4A | MAC + layer-2-gate | Memory tokens globally, extra gate at layer 2 |
| 4B | Static init + fine-tune | Pre-train memory MLP, then fine-tune with low theta |

## Implementation Tasks

### Required Code Changes

1. **Add `--memory-layers` flag** (train_olympiad.py)
   ```python
   parser.add_argument("--memory-layers", type=str, default="all",
       help="Comma-separated layer indices for memory (e.g., '2,15') or 'all'")
   ```

2. **Layer-specific memory in TitanBlock** (titanmac.py)
   - Move memory module into TitanBlock
   - Add `use_memory` flag per layer based on config
   - Memory injection as residual: `h = h + memory(h)` if enabled

3. **Test harness script** (scripts/run_memory_ablation.sh)
   ```bash
   #!/bin/bash
   for variant in baseline MAC MAG MAL; do
       python src/train_olympiad.py \
           --substage 2a \
           --titans-variant $variant \
           --max-steps 4000 \
           --eval-interval 500 \
           --run-name "ablation-$variant" \
           --wandb-project "memory-ablation"
   done
   ```

## Success Criteria

1. **Primary**: Find config where eval_loss tracks train_loss (gap < 0.1)
2. **Secondary**: Achieve 90%+ AIME accuracy on stage 2a by step 2000
3. **Tertiary**: Identify optimal layer placement for memory

## Timeline

- Phase 1: 2 hours (4 runs × 30 min each)
- Phase 2: Requires implementation (1 hour) + 2 hours testing
- Phase 3: 2 hours
- Phase 4: If needed based on Phase 1-3 results

## References

- Titans: arxiv 2501.00663
- Engram: arxiv 2601.07372, https://github.com/deepseek-ai/Engram
- Engram layer placement: layers 1, 15 (0-indexed) in 30-layer model
  - Scaled to 16 layers: layers 1, 8 (proportionally)
