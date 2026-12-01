# Research: Diffusion Training Infrastructure

## R1: VRAM Budget — Bidirectional vs Causal Attention

**Decision:** Bidirectional attention fits easily. No special handling needed.

**Findings:**
- At 88M params, batch=32, seq=330, bf16: **~7.7 GB** for either architecture
- Without FlashAttention (unavailable on 5090), the full S×S attention matrix is allocated regardless of causal masking — the difference is FLOPs only, not memory
- Max batch size on 32GB: **~150** without gradient checkpointing
- Diffusion adds negligible overhead (~5 MB for timestep conditioning)
- No gradient checkpointing needed at this scale

**Implication:** VRAM is a non-issue. We can use batch=32 comfortably with room to increase if needed.

## R2: Meta's DFM Reference Implementation

**Decision:** Follow Meta's `facebookresearch/flow_matching` patterns with simplifications for our scale.

**Key architectural details from reading Meta's source:**

### AdaLN-Zero Implementation
- Per block: one `nn.Linear(cond_dim, 6 * dim)` producing 6 vectors: shift_msa, scale_msa, gate_msa, shift_mlp, scale_mlp, gate_mlp
- Modulation: `x * (1 + scale) + shift`, gates applied as `residual + gate * sublayer_output`
- **All AdaLN weights zero-initialized** — at init the model is an identity-conditioned transformer
- `cond_dim` is separate from `hidden_size` — Meta uses 128 for cond_dim vs 768 hidden
- For our model (hs=512, cond_dim=128, 22 blocks): ~6.2M params overhead ≈ **7% of model**

### TimestepEmbedder
- Sinusoidal(256-dim) → Linear(256, cond_dim) → SiLU → Linear(cond_dim, cond_dim)
- Time input is scalar t ∈ [0, 1], output is cond_dim vector

### Training Loop
```
x_1 = batch["input_ids"]                          # clean tokens
x_0 = uniform_random(vocab_size, shape=x_1.shape)  # noise source
t = rand(batch_size) * (1 - 1e-3)                  # timestep
x_t = path.sample(t, x_0, x_1)                     # corrupt: coin flip per token
logits = model(x_t=x_t, time=t)                    # predict clean tokens
loss = cross_entropy(logits.flatten(0,1), x_1.flatten(0,1))  # simple CE
```

### Source Distribution
- **Uniform random** (not mask tokens) is recommended — gets 90.9 gen perplexity vs 128.9 for mask source
- This is what makes it DFM vs MDLM

### Loss Function
- **Cross-entropy** is the default and simplest: model predicts p(x_1 | x_t, t), CE against x_1
- Generalized KL is alternative (better perplexity: 82.1 vs 90.9, but more complex)
- Start with CE, try GenKL later if needed

### Sampling (Euler Solver)
```
x_t = random_tokens(gen_length)  # start from noise
for step in range(num_steps):
    p_1t = softmax(model(x_t, t).float(), -1)  # predict clean distribution
    x_1 = categorical(p_1t)                      # sample prediction
    rate = d_kappa / (1 - kappa)                  # exit rate
    jump_prob = 1 - exp(-h * rate * (1 - p_1t[x_t]))
    mask = rand < jump_prob                       # which tokens to update
    x_t[mask] = categorical(p_1t[mask])           # update jumping tokens
# Last step: just take argmax/sample of p_1t directly
```

**Critical: float64 for categorical sampling, float32 for softmax**

## R3: Gotchas from Meta's Implementation

1. **GradScaler + bf16 is dangerous** — Meta uses it but we already learned this lesson (scale grows unbounded with bf16). We'll skip GradScaler entirely.
2. **time_epsilon=1e-3** — don't sample t all the way to 1.0 (rate diverges)
3. **Zero-init is essential** — AdaLN modulation + final output projection must be zero-initialized
4. **x-prediction, not noise-prediction** — model predicts clean tokens p(x_1 | x_t, t)
5. **Sampling precision matters** — cast logits to float32 before softmax, use float64 for categorical
6. **CC-BY-NC license** — Meta's code is non-commercial. We implement our own, using their patterns as reference.

## R4: Design Decisions

### Noise Schedule
**Decision:** Linear schedule `kappa(t) = t`
**Rationale:** Meta's `PolynomialConvexScheduler(n=1)` is exactly this. Simplest option, proven to work. Can experiment with higher-order polynomials later.

### cond_dim
**Decision:** `cond_dim=128` (separate from `hidden_size=512`)
**Rationale:** Meta decouples these. 128 is sufficient for timestep conditioning and keeps overhead at ~7%. Using hidden_size (512) would waste parameters.

### Loss
**Decision:** Cross-entropy (not Generalized KL)
**Rationale:** Simpler, no singularity handling needed, good enough performance (90.9 vs 82.1 perplexity difference). We can always switch later.

### Activation Function
**Decision:** Keep SquaredReLU from blueberry (not switch to GELU)
**Rationale:** SquaredReLU has proven effective for our math domain. No reason to change what works.

### Answer Token Weighting
**Decision:** Apply answer weighting to diffusion loss on corrupted answer tokens only
**Rationale:** The curriculum's answer weighting (15x on answer tokens) should still apply — the model should focus more on getting answer tokens right. Weight loss by `answer_weight * corruption_mask * answer_region_mask`.

## R5: Alternatives Considered

| Decision | Chosen | Alternative | Why Not |
|----------|--------|-------------|---------|
| Source distribution | Uniform random | Mask tokens (MDLM) | Uniform gets better perplexity (Meta's results) |
| Timestep conditioning | AdaLN-Zero | Additive embedding | AdaLN-Zero is proven for DiT, identity at init |
| Timestep conditioning | AdaLN-Zero | No conditioning | DiffuGPT showed optional for MDLM, but we're doing DFM |
| Loss | Cross-entropy | Generalized KL | Simpler, no singularity, good enough |
| Noise schedule | Linear | Cosine | Linear proven sufficient, fewer hyperparams |
| Sampling steps | 64 default | 1024 (Meta default) | We have short sequences (330 tokens), 64 should suffice |
| Architecture base | Blueberry copy | From scratch | Reuse proven components (GQA, RoPE, SquaredReLU) |
