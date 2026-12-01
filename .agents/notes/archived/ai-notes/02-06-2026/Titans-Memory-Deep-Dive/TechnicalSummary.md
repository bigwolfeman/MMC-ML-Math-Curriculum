# Titans Neural Long-Term Memory: Deep Technical Reference

**Papers:**
- Titans: Learning to Memorize at Test Time (arXiv 2501.00663)
- MIRAS: It's All Connected (arXiv 2504.13173)
- Google Blog: Titans + MIRAS (research.google/blog)

**Purpose:** Reference document for debugging our TitanMAC implementation.

---

## 1. Core Memory Mechanism

The neural long-term memory M is a **deep MLP** (not an embedding table, not a fixed-size matrix). The MLP weights themselves ARE the memory. Information is stored by modifying the MLP's parameters via gradient descent at test time.

**Key insight:** This is meta-learning. The outer loop (standard backprop training) learns the projection matrices W_K, W_V, W_Q and gate parameters. The inner loop (test-time gradient descent) updates the MLP weights to memorize input associations.

### What is stored

The memory learns key-value associations. Given input x_t:
- k_t = x_t * W_K (key projection)
- v_t = x_t * W_V (value projection)

The MLP M learns to map keys to values: M(k_t) should approximate v_t. When it fails to do so (high prediction error = high "surprise"), the MLP weights are updated more aggressively.

### Memory Read (Retrieval)

**Paper notation: M*(q_t)** - the asterisk means "forward pass WITHOUT weight update" (inference mode only).

```
q_t = x_t * W_Q          # Query projection
y_t = M*(q_t)             # Forward pass through MLP, no gradient, no weight update
```

This is a simple forward pass through the MLP. Stop-gradient is applied to the MLP weights (not to the query), so the outer loop can still train W_Q.

### Memory Write (Update)

The write operation IS gradient descent on the MLP weights. The loss function measures how "surprised" the memory is by the current input.

---

## 2. Memory Update Equations (Exact)

### Associative Memory Loss (Eq. 12)

```
l(M_{t-1}; x_t) = ||M_{t-1}(k_t) - v_t||_2^2
```

This is MSE between what the memory predicts for key k_t and the actual target value v_t. Large loss = high surprise = the memory hasn't seen this pattern before.

### Momentum Update (Eq. 13) - "Surprise Accumulator"

```
S_t = eta_t * S_{t-1} - theta_t * grad_l(M_{t-1}; x_t)
```

Where:
- S_t = accumulated surprise (momentum buffer)
- eta_t = data-dependent momentum decay in [0,1] (how much past surprise persists)
- theta_t = data-dependent learning rate (how much current surprise matters)
- grad_l = gradient of associative loss w.r.t. ALL MLP weights

**Two components of surprise:**
- `eta_t * S_{t-1}` = "Past surprise" - memory of what was surprising recently
- `theta_t * grad_l` = "Momentary surprise" - how surprising is the current input

This is identical to SGD with momentum, except eta_t and theta_t are data-dependent (computed from the input via small learned networks).

### Weight Update with Forgetting (Eq. 14)

```
M_t = (1 - alpha_t) * M_{t-1} + S_t
```

Where:
- alpha_t = data-dependent forgetting rate in [0,1]
- alpha_t -> 0: retain all memory (no forgetting)
- alpha_t -> 1: forget everything (full reset)
- (1 - alpha_t) acts as weight decay / forget gate

**This is the complete update: mini-batch GD with momentum and weight decay.**

### Equivalence to Standard Optimization

The paper proves this is exactly equivalent to:
```
Mini-batch gradient descent with:
  - Momentum coefficient: eta_t (data-dependent)
  - Learning rate: theta_t (data-dependent)
  - Weight decay: alpha_t (data-dependent)
```

And that the forgetting gate (1 - alpha_t) is a generalization of:
- Mamba's forget gate
- xLSTM's forget gate
- LRU's decay factor

### Parallelizable Mini-Batch Form (Eq. 16)

For training efficiency, the sequential update is reformulated as:

```
M_t = beta_t * M_0 - SUM_{i=1}^{t} theta_i * (beta_t / beta_i) * grad_l(M_{t'}; x_i)
```

Where:
- beta_i = PRODUCT_{j=1}^{i} (1 - alpha_j) = cumulative decay
- t' = t - mod(t, b) = chunk-aligned position
- b = chunk size for mini-batch processing

For LINEAR memory (single-layer), this tensorizes to matmul operations:
```
SUM theta_i * (beta_b/beta_i) * grad_l(W_0; x_i) = Theta_b * B_b * (W_0 * X - X) * X^T
```

For DEEP memory (multi-layer MLP), the nonlinearity prevents full tensorization, but chunking still parallelizes within chunks.

Momentum recurrence `S_t = eta_t * S_{t-1} - theta_t * u_t` is computed via **parallel associative scan**.

---

## 3. Data-Dependent Gates

All three gates (alpha_t, eta_t, theta_t) are functions of the current input x_t:

### Forget Gate alpha_t
- Computes how much to forget from memory
- Output in [0, 1] via sigmoid
- Small 2-layer MLP: x -> hidden -> sigmoid
- **Should be initialized to output small values** (~0.001) for strong retention

### Decay Gate eta_t
- Computes momentum persistence
- Output in [0, 1] via sigmoid
- **Should be initialized to output large values** (~0.95) for strong momentum

### Learning Rate theta_t
- The paper says these "can be functions of tokens" but leaves specifics to implementation
- Can be input-dependent or chunk-level functions
- Our implementation uses a fixed scalar theta (not data-dependent)

**Paper note:** "We can make them functions of their chunk" for efficiency, meaning compute one alpha/eta/theta per chunk rather than per token.

---

## 4. DMGD: Deep Momentum Gradient Descent

**IMPORTANT DISTINCTION:** The paper's "DMGD" and what's in our `dmgd.py` are DIFFERENT things.

### Paper's DMGD (Memory Update Rule)
The paper's DMGD is the memory update equations above (Eq. 13-14). It's called "deep" because:
1. The memory M is a deep MLP (not linear)
2. The momentum is applied to gradient descent on this deep network
3. The gates are data-dependent (learned functions of input)

This is implemented in `neural_memory.py` as the `update()` method.

### Our `dmgd.py` (Outer-Loop Optimizer)
Our `dmgd.py` implements a DIFFERENT concept: a learned optimizer for the OUTER training loop where momentum computation itself is replaced by an MLP:
```
Standard: v_t = beta * v_{t-1} + g_t
DMGD:     v_t = MLP_phi(v_{t-1}, g_t, context)
```
The MLP outputs (scale, shift, damping) parameters that transform the momentum update.

These are separate systems:
- Paper DMGD = inner-loop memory update (gradient descent on MLP weights)
- Our dmgd.py = outer-loop optimizer (learned momentum for training the whole model)

---

## 5. Architecture Variants: MAC vs MAG vs MAL

### MAC: Memory as Context (Eq. 21-25)

The sequence is processed in **segments** (chunks). For each segment S^(i):

```
Step 1: RETRIEVE - h_t = M*_{t-1}(q_t)     where q_t = S^(t) * W_Q
Step 2: CONCAT  - S_tilde = [p_1...p_Np] || h_t || S^(t)
Step 3: ATTEND  - y_t = Attn(S_tilde)
Step 4: UPDATE  - M_t = M_{t-1}(y_t)        (gradient-based update)
Step 5: GATE    - o_t = y_t (*) M*_t(y_t)   (gated output)
```

**Key properties:**
- Memory tokens are CONCATENATED into the attention context
- This means attention can attend to memory (it's in the KV sequence)
- Segment processing ensures memory tokens are within attention window
- Attention helps determine what's useful before storing to memory
- The (*) gating operator: "normalize outputs using learnable vector-valued weights, followed by a non-linearity sigma(.)"

### MAG: Memory as Gate (Eq. 26-28)

Two PARALLEL branches combined via gating:

```
Step 1: PREPEND   - x_tilde = [p_1...p_Np] || x
Step 2: ATTEND    - y = SW-Attn*(x_tilde)     (sliding window attention)
Step 3: GATE      - o = y (*) M(x_tilde)      (memory gates attention output)
```

**Key properties:**
- Attention and memory run in PARALLEL (no segmentation needed)
- Sliding window attention = precise short-term memory
- Neural memory = fading long-term memory
- Gate combines them multiplicatively
- **Paper says gate uses INPUT x_tilde, not attention output y**

### MAL: Memory as Layer (Eq. 29-31)

SEQUENTIAL composition:

```
Step 1: PREPEND - x_tilde = [p_1...p_Np] || x
Step 2: MEMORY  - y = M(x_tilde)               (memory processes first)
Step 3: ATTEND  - o = SW-Attn(y)               (then attention)
```

**Key properties:**
- Memory compresses context BEFORE attention sees it
- Simpler than MAC/MAG
- Less expressive but more efficient
- Memory output feeds into attention as input

### LMM: Memory Only (No Attention)

Just the neural memory module alone, no attention at all. Demonstrates that the memory mechanism alone can function as a sequence model.

---

## 6. Memory-Attention Interaction Details

### Gating Operation ((*) operator)

The paper describes the gating as:
1. Normalize both branches using **learnable vector-valued weights** (like LayerNorm with learned scale)
2. Apply non-linearity sigma(.) to produce gate values
3. Element-wise multiply

This is NOT simple element-wise multiply. It's:
```
o = sigma(norm1(y)) * norm2(M(x))
```

Or equivalently, following our implementation:
```
gate = sigmoid(gate_proj(M*(y)))    # Memory output -> projection -> sigmoid
o = y * gate + y                     # Residual gating (our modification)
```

Our implementation uses **residual gating** (y * gate + y) instead of pure multiplicative gating (y * gate). This ensures the attention output is always preserved as a baseline.

### Persistent Memory Tokens

Learnable, input-independent parameters prepended to every sequence:
```
x_new = [p_1, p_2, ..., p_Np] || x
```

They serve three roles:
1. **Memory perspective:** Encode task-specific knowledge
2. **FFN perspective:** Act like feedforward network parameters (the paper draws an analogy between persistent tokens in attention and FFN layers)
3. **Technical perspective:** Mitigate attention sink / initial token bias

Persistent tokens get NO positional encoding (position-invariant). They attend bidirectionally to all tokens.

---

## 7. Convolution Details

The paper mentions: "Following recent modern linear recurrent models, we incorporate a 1D depthwise-separable convolution layer after each of the query, key, and value projections."

Specific parameters (kernel size, etc.) are NOT specified in the paper. This is common in recent SSM/recurrent models (Mamba, RWKV) where a short 1D conv (typically kernel_size=4) captures local patterns before the main sequence mixing.

**Our implementation does NOT include this convolution.**

---

## 8. MIRAS Framework (arXiv 2504.13173)

MIRAS unifies modern sequence models as online optimization over associative memory, with four design axes:

### Axis 1: Memory Architecture
- Vector (RetNet: d-dimensional)
- Matrix (Mamba, RWKV-7: d x n)
- 2-layer MLP (Titans, MIRAS variants)
- k-layer MLP (Titans-LMM)
- Non-parametric (Transformer attention)

### Axis 2: Attentional Bias (Loss Function)
- Dot-product: l = -2<M_t * k_t, v_t> (RetNet, Mamba)
- L2-MSE: l = ||M(k_t) - v_t||_2^2 (DeltaNet, Titans)
- L_p norm: l = ||M(k_t) - v_t||_p^p (Moneta)
- Huber loss: combines L2 (small errors) with L1 (large errors) (Yaad)

### Axis 3: Retention Gate (Regularization)
- None (basic Transformer, DeltaNet)
- L2 retention: ||W_t - alpha * W_{t-1}||_F^2 (RetNet, Mamba, Titans)
- L1 retention (HGRN2)
- KL divergence: KL(W_t || W_{t-1}) (Memora)

### Axis 4: Memory Algorithm (Optimizer)
- Gradient Descent (basic)
- GD with Momentum (Titans)
- Implicit GD (Longhorn)
- Newton's Method (Mesa-layer)

### Three New MIRAS Variants

**YAAD** (Huber loss + L2 retention):
```
Switches between MSE and MAE gradients based on prediction error:
  if ||M(k_t) - v_t|| <= delta_t:
    update = grad_l2(W; k_t, v_t)       # Normal MSE gradient
  else:
    update = delta_t * grad_l1(W; k_t, v_t)  # Capped L1 gradient
```
Robust against outlier tokens that would cause gradient explosion.

**MONETA** (L_p norm + L_q retention):
```
A_t = alpha_t * A_{t-1} - eta_t * grad_lp(W; k_t, v_t)
W_t = A_t / ||A_t||_q^{q-2}
```
The denominator normalization prevents unbounded parameter growth.

**MEMORA** (L2 loss + KL divergence retention):
```
W_t = Softmax(alpha_t * log(W_{t-1}) - eta_t * grad_l2(W; k_t, v_t))
```
Constrains memory weights to be a probability distribution. Softmax ensures W in [0,1] with sum=1.

---

## 9. Known Failure Modes and Limitations

### From the Papers

1. **Training efficiency:** Deeper memory (L_M=4) is slower due to deeper backprop through MLP at each step
2. **Complexity overhead:** More parameters than Mamba2 due to deep nonlinear transitions
3. **Memory overflow:** Even deep memory eventually overflows on very long sequences (forgetting mechanism mitigates but doesn't eliminate)
4. **Shallow memory expressivity:** Vector/matrix memory is fast O(d) but limited in what it can store
5. **Delta Rule limitations:** Moderate performance with long contexts (why Titans uses deep memory instead)

### From Our Implementation (Observed)

6. **Momentum explosion:** With eta~0.95, momentum can grow to ~20x gradient magnitude. Combined with high input norms (~6800), this overflows. Fixed with MAX_MOMENTUM_NORM=10.0 soft reset.
7. **NaN around step 440:** Caused by momentum accumulation + high input norms. Fixed with input normalization (RMSNorm on k, v) + momentum clamping.
8. **Shared RMSNorm bug:** Previously reused memory_mlp.output_norm for input normalization, causing shared state corruption. Fixed with separate input_norm_k, input_norm_v.
9. **W_K/W_V gradient starvation:** Triton path initially didn't propagate gradients to projection weights. Fixed with outer-loop re-computation of loss after inner-loop update.
10. **Gate initialization:** Gate starting at sigmoid(0)=0.5 washed out attention signal. Fixed by initializing gate bias to 3.0 (sigmoid(3)=0.95, mostly preserves attention).

---

## 10. Theoretical Properties

### Expressivity (Theorem 4.1)
Titans can solve problems BEYOND TC^0 complexity class. Transformers, diagonal linear recurrents, and DeltaNet are all limited to TC^0. This means Titans are theoretically more expressive for state tracking tasks.

### Connection to RNNs
The forget gate mechanism is proven to be a generalization of:
- Mamba's selective state reset
- xLSTM's forget gate
- LRU's exponential decay

All are special cases of the (1 - alpha_t) weight decay applied to memory parameters.

---

## 11. Key Differences: Paper vs Our Implementation

| Aspect | Paper | Our Implementation |
|--------|-------|--------------------|
| theta_t (LR) | Data-dependent (function of input) | Fixed scalar |
| Gating | Learned normalization + nonlinearity | sigmoid(linear(M*(y))) with residual |
| 1D Conv | Applied after Q/K/V projections | Not implemented |
| MAC gating | o = y (*) M*(y) (pure multiplicative) | o = y * gate + y (residual gating) |
| MAG gate source | Uses INPUT x_tilde | Uses INPUT x_combined (correct) |
| Chunk processing | Parallel via associative scan | Sequential segment loop |
| Memory loss contribution | Not explicitly added to main loss | Added: loss = ce_loss + memory_loss |
| Weight initialization | Not specified | Small normal (0.01-0.02 std) |
| Momentum buffer precision | Not discussed | Explicit float32 for numerical stability |

---

## 12. Quick Reference: Complete Update Algorithm

```python
# For each input x_t:

# 1. Project input
k_t = x_t @ W_K  # key
v_t = x_t @ W_V  # value
q_t = x_t @ W_Q  # query (for retrieval only)

# 2. Compute surprise (associative loss)
predicted = MLP_forward(M, k_t)           # M(k_t)
loss = ||predicted - v_t||^2              # MSE

# 3. Compute gradients of loss w.r.t. ALL MLP weights
grad = d(loss) / d(M_weights)

# 4. Compute data-dependent gates
alpha_t = forget_gate(x_t)               # in [0,1], how much to forget
eta_t = decay_gate(x_t)                  # in [0,1], momentum persistence
theta_t = learning_rate                   # fixed or data-dependent

# 5. Update momentum (surprise accumulator)
S_t = eta_t * S_{t-1} - theta_t * grad   # Eq. 13

# 6. Update memory weights
M_t = (1 - alpha_t) * M_{t-1} + S_t      # Eq. 14

# 7. Retrieve (separate from update)
output = MLP_forward(M_t, q_t)            # M*(q_t), no weight update
```
