# Neural Memory Silent Collapse in Long Training Runs

**Discovered:** 2026-03-07 (TitanBoard keyboard project)
**Severity:** Critical — silent failure, no loss spike
**Affects:** Any training run exceeding ~100K steps with `α_min > 0`

---

## What Happens

The memory MLP weights silently collapse to zero over long training runs. By step 700K,
weight norms read `0.0000` for every layer. The backbone co-adapts and compensates, so
the overall training loss shows no spike — the collapse is completely invisible in standard
training metrics.

```
# Diagnostic output at step 700K:
Memory MLP weight norms:
  layer 0: norm=0.0000, max=0.0000  ← COLLAPSED
  layer 1: norm=0.0000, max=0.0000
  ...
  layer 7: norm=0.0000, max=0.0000
Gate proj norm: 0.0000              ← ALSO COLLAPSED

# Word head output for ALL contexts:
"aheeeeeeesssssseeeeeeeeeeeeeeeee"  ← CONSTANT regardless of input
```

The memory degrades to a constant function. Downstream prediction heads that rely on
memory output also collapse since they receive zero-variance input across all contexts.

---

## Root Cause: Forgetting Accumulation

The Titans update equations (Section 3.1):

```
S_t = η * S_{t-1} - θ * ∇l(M; x)    (Eq. 13, momentum)
M_t = (1 - α) * M_{t-1} + S_t        (Eq. 14, weight update)
```

Both terms decay exponentially:

- **Weight decay:** `(1-α)^N` factor. At α_min=0.001 over 700K steps:
  `(0.999)^700000 ≈ e^{-700} ≈ 0` — original initialization contributes nothing.

- **Momentum decay:** η=0.95 per step. `(0.95)^700000 ≈ 0`.
  The only non-zero contribution to S comes from **recent** gradients.

The forgetting mechanism is designed for **inference-time adaptation within a document**,
not for 700K-step training runs. At inference time, the model processes a few thousand
tokens and forgets stale patterns to learn new ones. During training, the forgetting
accumulates catastrophically across millions of gradient steps.

### Why the backbone doesn't signal collapse

When memory weights approach zero, `retrieve(x)` returns near-zero vectors. The backbone
learns to gate this out (the MAG sigmoid gate → 0). Training loss continues falling because
the transformer layers compensate directly. No alarm fires.

### Why loss-based norm floors DON'T work (RMSNorm scale blindness)

`DeepMemoryMLP.forward()` applies `output_norm = RMSNorm()` to the output, normalizing
to unit norm regardless of weight scale. This means the MSE loss gradient has **zero
component in the weight-scale direction** — the gradient only adjusts the direction of
weights, never their magnitude. Adding a penalty term to the loss (quadratic, reciprocal,
etc.) cannot restore scale because the gradient of the MSE objective itself is scale-blind.

**Tested and failed:**
- Quadratic penalty `(FLOOR - ||W||)^2`: zero gradient at target, can't maintain equilibrium
- Reciprocal penalty `0.05/||W||`: gradient weaker than forgetting per step
  (`θ * g_reg = 0.000292 < α * ||W|| = 0.000414`)
- Both approaches: the MSE gradient and regularization gradient are orthogonal, MSE
  dominates the momentum direction

### Why this is different from weight decay

Adam's weight_decay would cause the same issue — **but only if memory MLP params are
included in the optimizer.** The correct implementation excludes them:

```python
# train.py: correct exclusion
memory_mlp_ids = set(id(p) for p in model.backbone.neural_memory.memory_mlp.parameters())
optimizer_params = [p for p in model.parameters() if id(p) not in memory_mlp_ids]
optimizer = optim.AdamW(optimizer_params, weight_decay=0.1)
```

Even with correct exclusion, the **inner-loop forgetting still causes collapse** over
long runs. The optimizer exclusion is necessary but not sufficient.

---

## Detection

Standard training logs don't show collapse. You must explicitly monitor weight norms:

```python
# Add to training loop at every log_interval:
if has_memory:
    stats = model.backbone.neural_memory.get_memory_stats()
    print(f"memory_param_norm={stats['memory_param_norm']:.3f}")
    if stats['memory_param_norm'] < 0.5:
        print("⚠️  COLLAPSE WARNING")
```

### Warning thresholds
| `memory_param_norm` | Status |
|---|---|
| > 5.0 | Healthy |
| 1.0 – 5.0 | Degrading, monitor closely |
| 0.1 – 1.0 | Early collapse, norm floor should fire |
| < 0.1 | Effective collapse, backbone compensating |
| ≈ 0.0 | Full collapse — restart required |

The collapse is **gradual**: norms typically fall from ~10 to ~0 over 300-500K steps.
Early detection at norm < 1.0 gives time to intervene without restarting.

---

## Fixes

### Fix 1: Hard Norm Floor on Weight Cache (PRIMARY DEFENSE — confirmed working)

Apply a hard norm floor DIRECTLY to the flat parameter cache, BEFORE the write-back
loop copies values to `param.data`. This is the only approach that works because it
bypasses the gradient system entirely — it's a direct constraint on weight magnitude.

**Critical implementation details:**
- Must target `_flat_param_cache[:mlp_numel]` (MLP linear layers only), NOT the full
  cache which includes `output_norm.scale` (~768 params with norm ~24 at init)
- Must be applied BEFORE the write-back loop, because write-back copies from cache
  to `param.data` — writing to `param.data` directly gets overwritten immediately
- Preserves weight direction (learned associations), only enforces scale

```python
# In NeuralMemory.update(), inside the torch.no_grad() block,
# AFTER momentum update, BEFORE write-back loop:

# Forgetting + momentum update
self._flat_param_cache.mul_(1.0 - alpha_val)
self._flat_param_cache.add_(self.momentum_S)

# Hard norm floor — preserves direction, enforces scale
NORM_FLOOR_MLP = 1.0
mlp_numel = sum(p.numel() for p in self.memory_mlp.mlp.parameters())
mlp_slice = self._flat_param_cache[:mlp_numel]
mlp_norm = mlp_slice.norm()
if 1e-6 < mlp_norm < NORM_FLOOR_MLP:
    mlp_slice.mul_(NORM_FLOOR_MLP / mlp_norm)

# Write-back to param.data (existing code)
for (offset, shape), param in zip(self._param_offsets, self.memory_mlp.parameters()):
    numel = param.numel()
    param.data.copy_(self._flat_param_cache[offset:offset+numel].view(shape).to(original_dtype))
```

**Verified:** `mem_norm=1.000` held from step 300 through step 50K+ in TitanBoard training.

### Fix 2: Skip update() During Warmup

During warmup (first `memory_warmup_steps`), `mem_alpha=0` gates the memory OUTPUT to
zero — the backbone doesn't see memory at all. But if `update()` still runs, the inner-loop
GD applies forgetting `(1-α)^N` without any corrective gradient signal (RMSNorm makes
MSE gradient scale-blind). Result: 400 steps of warmup → norm drops from ~42 to 0.27.

```python
# In backbone forward(), guard the update call:
if mem_alpha > 0:
    if self.training or self.config.enable_test_time_memory:
        memory_loss = self.neural_memory.update(x)
    else:
        memory_loss = self.neural_memory.compute_loss(x)
else:
    # During warmup: no update, no forgetting accumulation
    memory_loss = torch.zeros(1, device=x.device).squeeze()
```

### Fix 3: Periodic Momentum Reset

Reset `momentum_S` every N steps. This clears the decaying S accumulation without touching
the learned MLP weights. The momentum buffer restarting from zero is fine — it refills
immediately from fresh gradients. This mirrors what Olympiad-AI does at stage transitions.

```python
# In training loop:
MOMENTUM_RESET_INTERVAL = 50_000
if step > 0 and step % MOMENTUM_RESET_INTERVAL == 0:
    model.backbone.neural_memory.reset_momentum()
    # reset_momentum() zeros momentum_S — MLP weights preserved
```

**DO NOT call `reset_memory()`** — that re-randomizes the MLP weights, destroying all
learned associative patterns and causing catastrophic mode collapse (confirmed 2026-02-07
in Olympiad-AI, see comment in `train_olympiad.py:3429`).

### Fix 4: Weight Norm Monitoring + Wandb

Log `memory_param_norm` and `momentum_norm` at every eval. This is the earliest possible
signal of collapse and costs < 1ms per call.

```python
stats = neural_memory.get_memory_stats()
wandb.log({
    "train/memory_param_norm": stats["memory_param_norm"],
    "train/memory_momentum_norm": stats["momentum_norm"],
})
```

### Fix 5 (Optional): Disable Forgetting During Training

Set `alpha_min=alpha_max=0` during offline training — the memory sees each batch exactly
once and never forgets. Re-enable forgetting at inference time for adaptation. This is the
most conservative fix but loses the curriculum-aware forgetting behavior.

---

## What Does NOT Work

### Loss-based norm penalties (any form)
The RMSNorm output normalization in DeepMemoryMLP makes the MSE loss gradient
scale-invariant. No loss term can restore weight scale because gradients flow through
RMSNorm which normalizes away scale information. The forgetting term `(1-α)*M` acts
directly on scale and has no gradient-based counterforce. Only a direct constraint
(Fix 1: hard norm floor) works.

### Writing to `param.data` after the write-back loop
The write-back loop copies from `_flat_param_cache` to `param.data`. Any modification
to `param.data` after write-back is immediately correct, but gets overwritten on the
NEXT call to `update()`. Must modify the cache, not the params.

---

## Implemented In

- `<titanboard-repo>/model/src/memory.py` — hard norm floor (Fix 1)
- `<titanboard-repo>/model/src/model.py` — warmup skip (Fix 2)
- `<titanboard-repo>/model/training/train.py` — momentum reset (Fix 3) + monitoring (Fix 4)

---

## Related

- `docs/neural-memory-hyperparameters.md` — hyperparameter constraints for memory stability
- `docs/NEURAL_MEMORY_INVESTIGATION.md` — earlier investigation history
- `src/train_olympiad.py:3429` — stage-transition momentum reset (NOT weight reset)
- TitanBoard CLAUDE.md: `memory_theta_lr=0.001` (0.01 causes cascade collapse from loss spikes)
