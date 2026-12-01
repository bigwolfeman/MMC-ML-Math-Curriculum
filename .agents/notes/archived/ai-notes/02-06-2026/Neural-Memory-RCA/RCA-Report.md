# Neural Memory Root Cause Analysis Report

**Date**: 2026-02-07
**Branch**: `audit/neural-memory-rca`
**Investigator**: Claude Opus 4.6

## Executive Summary

The Titans neural memory (MAC variant) causes **catastrophic training collapse** on math data at ~250-500 steps. The root cause is **unstable gradient paths through memory tokens** created by the straight-through estimator in `retrieve()`. The fix is to **detach memory tokens from the gradient graph**, allowing memory to serve as read-only context. With this fix, TitanMAC achieves **100% gen_em** at 1000 steps, matching the Blueberry baseline.

## Bugs Found & Fixed

### Bug #1-4 (Previous Session)
1. **autograd.grad() crash under no_grad** (SHOWSTOPPER): Memory update crashes during eval. ALL prior AIME evals were invalid.
2. **Wrapper delegation broken**: TitanMACWrapper didn't expose neural_memory/generation_mode.
3. **0.1x gradient scaling**: Straight-through estimator weakened W_K gradients 10x.
4. **Dead gate init**: sigmoid(3.0)=0.95, derivative=0.045 (essentially constant).

### Bug #5: Memory MLP Divergence → Training Collapse (NEW, THIS SESSION)

**Symptoms**: Training loss collapses from ~0.2 to ~7.0 at step 250-300, never recovers. 0% generation accuracy after collapse.

**Root Cause Chain**:
1. Memory MLP weights persist across batches (only momentum reset per batch)
2. Math problems have unique numerical patterns (unlike NLP with repeating syntax)
3. Each batch's inner-loop SGD pushes MLP weights in different directions → **random walk in weight space**
4. Memory loss monotonically increases (0.3 → 0.8 over 1000 steps) confirming non-convergence
5. Noisy MLP outputs are injected into attention via `h_proj` (memory prepend) and `gate` (output modulation)
6. These carry gradients through the straight-through estimator `(q - q.detach())` in `retrieve()`
7. The fake gradients (zero value but nonzero gradient) create unstable gradient paths
8. Gradient norms explode (0.5 → 75 → 26,649) → training collapses

**Evidence**:

| Experiment | Collapse Step | Gen EM @ 200 | Gen EM @ 1000 |
|-----------|---------------|--------------|---------------|
| TitanMAC + Memory (original) | ~250 | 92% | 0% |
| TitanMAC NO Memory | Never | 100% | 100% |
| Blueberry Baseline | Never | 100% | 100% |
| Memory coeff=0.0 | ~900 | 100% | 0% |
| Memory coeff=0.01 | ~500 | 100% | 0% |
| Memory coeff=0.1 | ~700 | 88% | 12% |
| Memory coeff=1.0 | ~550 | 92% | 0% |

Memory loss coefficient only delays collapse, doesn't prevent it. Even coeff=0 collapses because gradient flows through memory tokens via CE loss → attention → memory tokens → retrieve() → straight-through.

### Fix: Detach Memory Tokens

Three changes in `forward_mac()` (titanmac.py):

```python
# 1. Detach memory prepend tokens
h_proj = h_proj.detach()

# 2. Detach gate values
gate = torch.sigmoid(gate_proj).detach()

# 3. Don't add memory_loss to backward loss
output["loss"] = ce_loss  # was: ce_loss + memory_loss
```

**Fix Results**:

| Fix Mode | Gen EM @ 200 | Gen EM @ 600 | Gen EM @ 1000 | Max Grad |
|----------|--------------|--------------|---------------|----------|
| **detach_memory** | **100%** | **100%** | **100%** | 4.2 |
| quality_gate | 100% | 100% | 84% | 6097 |
| per_batch_reset | 100% | 0% | 0% | 735K |
| no_gate_residual | 0% | 0% | 0% | 14.5M |

## Architecture Notes

### Double Retrieval (Not in Paper)
`forward_mac` performs TWO `retrieve()` calls per segment:
1. Line 309: Retrieval for attention context prepend (MAC from paper)
2. Line 375: Retrieval for output gating (MAG from paper, NOT part of MAC)

This hybrid MAC+MAG is not in the Titans paper. Pure MAC only prepends. Pure MAG only gates.

### Gating Formula
Current: `o = y * gate + y = y * (1 + gate)` — never suppresses (min 1x), only amplifies
Paper MAG: `o = y * gate` — can suppress to 0
The residual `+y` is essential (no_gate_residual collapses instantly).

### Memory MLP Mismatch for Math
The Titans memory MLP learns associative patterns via inner-loop gradient descent. For NLP (repeating syntax, common phrases), patterns accumulate usefully. For math:
- Each problem has unique numbers → conflicting SGD updates
- No repeating patterns to learn → memory outputs diverge
- Memory serves as noise injector rather than useful context

With detach, the noisy memory outputs are still prepended to attention, but the model's attention heads learn to ignore them (or extract whatever marginal signal exists). The key is that the noise doesn't corrupt gradients.

## Files Modified

- `src/titans_core/models/titanmac.py`: Gate init 3.0→0.0, h_proj.detach(), gate.detach(), loss=ce_loss
- `src/titans_core/memory/neural_memory.py`: enable_grad() wrapper, conditional retain_graph, removed 0.1x scaling
- `src/models/titanmac_wrapper.py`: Added neural_memory and _generation_mode properties

## Experiment Scripts

- `experiments/neural_memory_rca/eval_loss_ablation.py` — 3 models, eval loss comparison + ablation
- `experiments/neural_memory_rca/memory_loss_scaling.py` — 4 memory loss coefficients
- `experiments/neural_memory_rca/memory_reset_fix.py` — 4 fix approaches
- `experiments/neural_memory_rca/verify_fix.py` — Final verification of codebase fix

## Open Questions

1. **Is detached memory providing any value?** Need to compare TitanMAC+Memory(detached) vs TitanMAC-NoMem on longer training to see if memory tokens help at all when detached.
2. **Would longer sequences help?** At seq_len=330 with segment_size=512, there's only 1 segment. Memory never gets to "remember" across segments. Longer sequences might show memory benefit.
3. **Can the inner-loop be stabilized?** EMA, smaller LR, or explicit regularization might prevent MLP divergence, potentially enabling gradient flow.
