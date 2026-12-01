# SnellOptimizer v1.1 Implementation Plan

## Overview

Refactor SnellOptimizer to properly implement Snell's law dynamics for navigating
foam-like loss landscapes, incorporating empirical observations from grokking experiments.

**Key empirical findings driving this design:**
- EMA window of 50 steps gives interpretable nested frequency curves
- lm_head typically settles first during grokking (per-layer behavior differs)
- Phase transitions show as: LR pattern shift → loss/eval settle
- Gradient explosions correlate with helper weight shedding
- Parameter update count shrinks during grokking except during shedding events
- Sequential 1-dim-at-a-time optimization near generalization

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      SnellOptimizer v1.1                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────┐    ┌──────────────────┐                  │
│  │ TransitionDetector│    │  GrokModeDetector │                  │
│  │ - d²L/dt² tracking│    │ - param update count│                │
│  │ - spike detection │    │ - gradient sparsity │                │
│  │ - phase labeling  │    │ - settling detection│                │
│  └────────┬─────────┘    └────────┬──────────┘                  │
│           │                       │                             │
│           └───────────┬───────────┘                             │
│                       ▼                                         │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              CoarseContextManager                        │   │
│  │  - Recomputes at transitions / every 500 steps           │   │
│  │  - Provides "which basin" context to fine-scale MLP      │   │
│  │  - Tracks basin history for meta-learning                │   │
│  └─────────────────────────┬───────────────────────────────┘   │
│                            │ n_context (quasi-static)           │
│                            ▼                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              PerLayerRefractiveIndex                     │   │
│  │  - n_mlp per group OR shared with group embedding        │   │
│  │  - Input: [grad_stats, momentum_stats, d²L/dt², context] │   │
│  │  - Output: n(θ) per layer/group                          │   │
│  └─────────────────────────┬───────────────────────────────┘   │
│                            │ n_current[n_groups]                │
│                            ▼                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              SnellVelocityUpdate                         │   │
│  │  - Temporal dn/dt from EMA (window=50)                   │   │
│  │  - Principled Snell blend weights                        │   │
│  │  - Per-parameter velocity state                          │   │
│  └─────────────────────────┬───────────────────────────────┘   │
│                            │ updates                            │
│                            ▼                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              OpticalPathMetaObjective                    │   │
│  │  - Minimize: optical_path / loss_progress                │   │
│  │  - Instability penalty during transitions                │   │
│  │  - Per-layer efficiency tracking                         │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Phase 1: Core Physics Fixes

### 1.1 Remove Double Blend

**Current (wrong):**
```python
v_new = effective_decay * v + (1 - effective_decay) * grad
update = self.snell_strength * v_new + (1 - self.snell_strength) * grad  # REMOVE
```

**Fixed:**
```python
# Single blend based on Snell physics
v_new = self._snell_velocity_update(grad, v, dn_dt)
update = v_new  # No escape hatch
```

**Files:** `snell_optimizer.py`
**Lines:** ~500-550

### 1.2 Fix Physics Direction

**Current (backwards):**
```python
# dense → lean on momentum (WRONG)
# sparse → lean on gradient (WRONG)
```

**Fixed:**
```python
# dense (dn/dt > 0) → bend toward gradient (normal)
# sparse (dn/dt < 0) → bend toward momentum (tangent)
```

### 1.3 Smooth dn/dt Estimation

**Implementation:**
```python
class SnellVelocityState:
    def __init__(self, param_shape, device, ema_window=50):
        self.velocity = torch.zeros(param_shape, device=device)
        self.n_history = []
        self.n_history_len = 10  # Keep some history for debugging

        # EMA-based dn/dt (primary signal)
        self.dn_dt_ema = 0.0
        self.ema_decay = 1.0 - (1.0 / ema_window)  # 0.98 for window=50

        self.step_count = 0

    def update(self, n_current: float):
        """Update state with new n value."""
        if self.n_history:
            dn = n_current - self.n_history[-1]
            self.dn_dt_ema = self.ema_decay * self.dn_dt_ema + (1 - self.ema_decay) * dn

        self.n_history.append(n_current)
        if len(self.n_history) > self.n_history_len:
            self.n_history.pop(0)

        self.step_count += 1

    def get_dn_dt(self) -> float:
        """Get smoothed temporal gradient of n."""
        return self.dn_dt_ema
```

---

## Phase 2: Transition Detection

### 2.1 TransitionDetector Class

```python
class TransitionDetector:
    """
    Detects phase transitions in training via d²L/dt² spike analysis.

    The Euler disc metaphor: as the optimizer approaches a phase transition,
    the "wobble frequency" (captured by d²L/dt²) increases, then spikes
    before settling into the new phase.
    """

    def __init__(
        self,
        window_size: int = 100,
        spike_threshold_sigma: float = 3.0,
        min_steps_between_transitions: int = 100,
        ema_decay: float = 0.98,  # window ≈ 50
    ):
        self.window_size = window_size
        self.spike_threshold_sigma = spike_threshold_sigma
        self.min_steps_between_transitions = min_steps_between_transitions
        self.ema_decay = ema_decay

        # Loss tracking
        self.loss_history = []
        self.d2L_dt2_history = []
        self.d2L_dt2_ema = 0.0
        self.d2L_dt2_ema_sq = 0.0  # For variance estimation

        # Transition state
        self.steps_since_transition = 0
        self.transition_count = 0
        self.in_transition = False

        # Phase labeling
        self.current_phase = "exploration"  # exploration, transition, grokking

    def update(self, loss: float) -> dict:
        """
        Update detector with new loss value.

        Returns dict with:
            - transition_detected: bool
            - d2L_dt2: float (current)
            - d2L_dt2_zscore: float
            - phase: str
        """
        self.loss_history.append(loss)
        self.steps_since_transition += 1

        # Compute d²L/dt² via finite differences
        if len(self.loss_history) >= 3:
            d2L = (self.loss_history[-1]
                   - 2 * self.loss_history[-2]
                   + self.loss_history[-3])
        else:
            d2L = 0.0

        self.d2L_dt2_history.append(abs(d2L))

        # Update EMA statistics
        self.d2L_dt2_ema = (self.ema_decay * self.d2L_dt2_ema +
                           (1 - self.ema_decay) * abs(d2L))
        self.d2L_dt2_ema_sq = (self.ema_decay * self.d2L_dt2_ema_sq +
                               (1 - self.ema_decay) * d2L ** 2)

        # Compute z-score
        variance = self.d2L_dt2_ema_sq - self.d2L_dt2_ema ** 2
        std = max(variance ** 0.5, 1e-8)
        z_score = (abs(d2L) - self.d2L_dt2_ema) / std

        # Spike detection
        transition_detected = (
            z_score > self.spike_threshold_sigma and
            self.steps_since_transition > self.min_steps_between_transitions and
            len(self.loss_history) > self.window_size
        )

        if transition_detected:
            self.transition_count += 1
            self.steps_since_transition = 0
            self.in_transition = True
            self._update_phase()
        elif self.in_transition and z_score < 1.0:
            # Transition settling
            self.in_transition = False
            self._update_phase()

        # Trim history
        if len(self.loss_history) > self.window_size * 2:
            self.loss_history = self.loss_history[-self.window_size:]
            self.d2L_dt2_history = self.d2L_dt2_history[-self.window_size:]

        return {
            "transition_detected": transition_detected,
            "d2L_dt2": d2L,
            "d2L_dt2_abs": abs(d2L),
            "d2L_dt2_zscore": z_score,
            "phase": self.current_phase,
            "transition_count": self.transition_count,
            "in_transition": self.in_transition,
        }

    def _update_phase(self):
        """Update phase label based on transition history."""
        if self.transition_count == 0:
            self.current_phase = "exploration"
        elif self.in_transition:
            self.current_phase = "transition"
        elif self.transition_count >= 2:
            # Multiple transitions suggest we're in grokking territory
            self.current_phase = "grokking"
        else:
            self.current_phase = "post_transition"
```

### 2.2 GrokModeDetector Class

```python
class GrokModeDetector:
    """
    Detects grokking mode via gradient sparsity and parameter update patterns.

    Key signals:
    - Shrinking number of parameters with significant gradients
    - Occasional gradient explosions (helper weight shedding)
    - Low but stable loss with improving eval
    """

    def __init__(
        self,
        sparsity_threshold: float = 0.01,  # Gradient magnitude threshold
        shrink_window: int = 100,
        explosion_threshold: float = 5.0,  # Multiplier over baseline
    ):
        self.sparsity_threshold = sparsity_threshold
        self.shrink_window = shrink_window
        self.explosion_threshold = explosion_threshold

        self.active_param_counts = []
        self.grad_norm_history = []
        self.grad_norm_ema = 0.0
        self.ema_decay = 0.98

        self.in_grok_mode = False
        self.shedding_event = False

    def update(self, model: nn.Module) -> dict:
        """
        Analyze gradient patterns to detect grok mode.

        Call after backward() but before optimizer.step().
        """
        # Count parameters with significant gradients
        active_count = 0
        total_count = 0
        grad_norm_sq = 0.0

        for p in model.parameters():
            if p.grad is not None:
                total_count += p.numel()
                significant = (p.grad.abs() > self.sparsity_threshold).sum().item()
                active_count += significant
                grad_norm_sq += p.grad.pow(2).sum().item()

        grad_norm = grad_norm_sq ** 0.5
        active_ratio = active_count / max(total_count, 1)

        self.active_param_counts.append(active_ratio)
        self.grad_norm_history.append(grad_norm)

        # Update EMA
        self.grad_norm_ema = (self.ema_decay * self.grad_norm_ema +
                              (1 - self.ema_decay) * grad_norm)

        # Detect gradient explosion (shedding event)
        self.shedding_event = grad_norm > self.explosion_threshold * self.grad_norm_ema

        # Detect grok mode: shrinking active params over window
        if len(self.active_param_counts) >= self.shrink_window:
            early = sum(self.active_param_counts[-self.shrink_window:-self.shrink_window//2])
            late = sum(self.active_param_counts[-self.shrink_window//2:])
            shrinking = late < early * 0.9  # 10% reduction
            self.in_grok_mode = shrinking

        # Trim history
        if len(self.active_param_counts) > self.shrink_window * 2:
            self.active_param_counts = self.active_param_counts[-self.shrink_window:]
            self.grad_norm_history = self.grad_norm_history[-self.shrink_window:]

        return {
            "active_param_ratio": active_ratio,
            "grad_norm": grad_norm,
            "in_grok_mode": self.in_grok_mode,
            "shedding_event": self.shedding_event,
        }
```

---

## Phase 3: Hierarchical Context

### 3.1 CoarseContextManager

```python
class CoarseContextManager:
    """
    Manages coarse-scale context that changes only at transitions.

    The coarse context represents "which basin are we in" and is
    quasi-static between phase transitions.
    """

    def __init__(
        self,
        n_groups: int,
        device: torch.device,
        recompute_interval: int = 500,  # Fallback periodic recompute
    ):
        self.n_groups = n_groups
        self.device = device
        self.recompute_interval = recompute_interval

        # Coarse context vector (provided to fine-scale n_mlp)
        self.context = torch.ones(n_groups, device=device)

        # Long-timescale EMAs for coarse features
        self.grad_ema_coarse = None  # Initialized on first update
        self.loss_ema_coarse = 0.0
        self.ema_decay_coarse = 0.999  # ~1000 step window

        self.steps_since_update = 0
        self.basin_id = 0  # Increments at each transition

    def should_update(self, transition_detected: bool) -> bool:
        """Check if coarse context should be recomputed."""
        return (
            transition_detected or
            self.steps_since_update >= self.recompute_interval
        )

    def update(
        self,
        stats: torch.Tensor,  # Current fine stats
        loss: float,
        force: bool = False,
    ):
        """Update coarse context."""
        self.steps_since_update += 1

        # Update coarse EMAs (always, for smooth tracking)
        if self.grad_ema_coarse is None:
            self.grad_ema_coarse = stats[:, 0].clone()  # grad_norm per group
        else:
            self.grad_ema_coarse = (self.ema_decay_coarse * self.grad_ema_coarse +
                                    (1 - self.ema_decay_coarse) * stats[:, 0])

        self.loss_ema_coarse = (self.ema_decay_coarse * self.loss_ema_coarse +
                                (1 - self.ema_decay_coarse) * loss)

        if not force and not self.should_update(False):
            return

        # Recompute context
        # Context encodes: relative gradient activity per group vs baseline
        if self.grad_ema_coarse is not None:
            grad_activity = stats[:, 0] / (self.grad_ema_coarse + 1e-8)
            self.context = torch.clamp(grad_activity, 0.1, 10.0)

        self.steps_since_update = 0

    def on_transition(self, stats: torch.Tensor, loss: float):
        """Called when transition detector fires."""
        self.basin_id += 1
        self.update(stats, loss, force=True)

    def get_context(self) -> torch.Tensor:
        """Get current coarse context for fine-scale conditioning."""
        return self.context.clone()
```

---

## Phase 4: Principled Snell Blending

### 4.1 Snell Blend Weight Derivation

```python
def compute_snell_blend_weights(
    momentum: torch.Tensor,
    grad: torch.Tensor,
    dn_dt: float,
    n_current: float,
) -> Tuple[float, float]:
    """
    Derive blend weights from Snell's law physics.

    Snell's law: n₁ sin(θ₁) = n₂ sin(θ₂)

    Args:
        momentum: Current velocity/momentum direction
        grad: Current gradient (acts as "normal" to level set)
        dn_dt: Temporal gradient of n (positive = entering denser)
        n_current: Current refractive index

    Returns:
        (grad_weight, momentum_weight) for direction blending
    """
    # Flatten for computation
    m_flat = momentum.flatten()
    g_flat = grad.flatten()

    m_norm = torch.norm(m_flat)
    g_norm = torch.norm(g_flat)

    if m_norm < 1e-8 or g_norm < 1e-8:
        return 0.5, 0.5  # Neutral blend

    # Normalize
    m_hat = m_flat / m_norm
    g_hat = g_flat / g_norm

    # Incident angle: angle between momentum and gradient (normal)
    cos_theta1 = torch.dot(m_hat, g_hat).clamp(-1, 1)
    sin_theta1_sq = 1 - cos_theta1 ** 2
    sin_theta1 = sin_theta1_sq.sqrt()

    # Estimate n_ratio from dn/dt
    # If dn/dt > 0: entering denser (n_next > n_current)
    # If dn/dt < 0: entering sparser (n_next < n_current)
    # Use small perturbation approximation
    n_next = n_current + dn_dt  # First-order estimate
    n_next = max(0.1, min(5.0, n_next))  # Clamp to reasonable range
    n_ratio = n_current / n_next

    # Snell's law: sin(θ₂) = n_ratio * sin(θ₁)
    sin_theta2 = n_ratio * sin_theta1

    # Total internal reflection check
    if sin_theta2.abs() > 1.0:
        # TIR: strong deflection toward normal (gradient)
        return 0.85, 0.15

    # Refraction angle
    cos_theta2_sq = 1 - sin_theta2 ** 2
    cos_theta2 = cos_theta2_sq.sqrt()

    # The blend determines how much to rotate from momentum toward gradient
    # θ₁ → θ₂: if θ₂ < θ₁, we bend toward gradient (normal)
    #          if θ₂ > θ₁, we bend away from gradient (toward tangent)

    if sin_theta1 < 1e-6:
        # Already aligned with gradient
        return 0.5, 0.5

    # Ratio of angles (small angle approximation: sin ≈ θ)
    angle_ratio = (sin_theta2 / sin_theta1).item()
    angle_ratio = max(0.1, min(2.0, angle_ratio))

    # Map to blend weights
    # angle_ratio < 1: bending toward gradient (entering denser or TIR)
    # angle_ratio > 1: bending away from gradient (entering sparser)
    # angle_ratio = 1: no bending

    # Gradient weight increases as angle_ratio decreases
    grad_weight = 0.5 + 0.35 * (1.0 - angle_ratio)
    grad_weight = max(0.15, min(0.85, grad_weight))
    momentum_weight = 1.0 - grad_weight

    return grad_weight, momentum_weight
```

---

## Phase 5: Optical Path Meta-Objective

### 5.1 OpticalPathMetaLoss

```python
class OpticalPathMetaLoss:
    """
    Meta-objective based on minimizing optical path length per unit loss progress.

    Physics grounding: Fermat's principle - light takes the path of least time.
    For optimization: minimize integral of n(θ) * ||dθ|| while making loss progress.

    Proxy: optical_path / loss_progress = cost per unit improvement
    """

    def __init__(
        self,
        n_groups: int,
        device: torch.device,
        instability_weight: float = 0.1,
        regularization_weight: float = 0.01,
    ):
        self.n_groups = n_groups
        self.device = device
        self.instability_weight = instability_weight
        self.regularization_weight = regularization_weight

        # Tracking for loss progress
        self.loss_ema = 0.0
        self.loss_ema_decay = 0.99
        self.prev_loss_ema = 0.0

        # Step norm tracking
        self.step_norms_ema = torch.zeros(n_groups, device=device)

    def compute(
        self,
        n_pred: torch.Tensor,  # [n_groups]
        step_norms: torch.Tensor,  # [n_groups] or scalar
        current_loss: float,
        d2L_dt2: float,
        in_transition: bool,
    ) -> torch.Tensor:
        """
        Compute meta-loss for n_mlp training.

        Returns scalar loss tensor for backpropagation.
        """
        # Update loss EMA
        self.prev_loss_ema = self.loss_ema
        self.loss_ema = self.loss_ema_decay * self.loss_ema + (1 - self.loss_ema_decay) * current_loss

        # Loss progress (positive = improving)
        loss_progress = self.prev_loss_ema - self.loss_ema
        loss_progress = max(abs(loss_progress), 1e-8)  # Use absolute value, floor at epsilon

        # Optical path length = n * ||step||
        if step_norms.dim() == 0:
            step_norms = step_norms.expand(self.n_groups)
        optical_path = (n_pred * step_norms).sum()

        # Primary objective: minimize optical path per unit progress
        efficiency_loss = optical_path / loss_progress

        # Instability penalty: high d²L/dt² without progress is bad
        instability_penalty = (d2L_dt2 ** 2) / (loss_progress + 1e-6)

        # During transitions, increase instability penalty
        if in_transition:
            instability_penalty = instability_penalty * 3.0

        # Regularization: prevent n from collapsing
        n_reg = F.relu(0.3 - n_pred.mean()) * 10.0  # Penalty if n < 0.3
        n_reg = n_reg + F.relu(n_pred.mean() - 3.0) * 10.0  # Penalty if n > 3.0

        # Total loss
        meta_loss = (
            efficiency_loss +
            self.instability_weight * instability_penalty +
            self.regularization_weight * n_reg
        )

        return meta_loss
```

---

## Phase 6: Main Optimizer Integration

### 6.1 SnellOptimizer v1.1 Class Structure

```python
class SnellOptimizerV11(DeepNestedOptimizer):
    """
    SnellOptimizer v1.1: Fixed physics + transition detection + hierarchical context.

    Changes from v1.0:
    - Removed snell_strength (commit to physics)
    - Fixed direction blending (dense → gradient, sparse → momentum)
    - Added TransitionDetector for phase awareness
    - Added GrokModeDetector for grokking phase handling
    - Added CoarseContextManager for hierarchical n
    - Replaced meta-objective with optical path minimization
    - EMA window configurable (default 50 based on empirical findings)
    """

    def __init__(
        self,
        model: nn.Module,
        base_lr: float = 1e-3,

        # Snell physics
        n_mode: str = "learned",  # learned, gradient, trajectory, hybrid
        momentum_base: float = 0.9,
        n_min: float = 0.3,
        n_max: float = 3.0,

        # EMA configuration (empirically validated)
        ema_window: int = 50,

        # Transition detection
        enable_transition_detector: bool = True,
        transition_threshold_sigma: float = 3.0,
        min_steps_between_transitions: int = 100,

        # Grok mode detection
        enable_grok_detector: bool = True,
        grok_sparsity_threshold: float = 0.01,

        # Coarse context
        coarse_recompute_interval: int = 500,

        # Ablation switches
        version: str = "v1.1",  # For logging/tracking

        **kwargs,
    ):
        # Force disable CMS (we handle momentum ourselves)
        kwargs["use_cms_updates"] = False
        super().__init__(model, base_lr=base_lr, **kwargs)

        self.version = version
        self.ema_window = ema_window
        self.ema_decay = 1.0 - (1.0 / ema_window)
        self.momentum_base = momentum_base
        self.n_min = n_min
        self.n_max = n_max
        self.n_mode = n_mode

        # Transition detector
        self.enable_transition_detector = enable_transition_detector
        if enable_transition_detector:
            self.transition_detector = TransitionDetector(
                window_size=ema_window * 2,
                spike_threshold_sigma=transition_threshold_sigma,
                min_steps_between_transitions=min_steps_between_transitions,
                ema_decay=self.ema_decay,
            )
        else:
            self.transition_detector = None

        # Grok mode detector
        self.enable_grok_detector = enable_grok_detector
        if enable_grok_detector:
            self.grok_detector = GrokModeDetector(
                sparsity_threshold=grok_sparsity_threshold,
            )
        else:
            self.grok_detector = None

        # Coarse context manager
        self.coarse_manager = CoarseContextManager(
            n_groups=self.n_groups,
            device=self.device,
            recompute_interval=coarse_recompute_interval,
        )

        # n_mlp with context input
        n_input_dim = 6 + 1  # base stats + coarse context
        self.n_mlp = RefractiveIndexMLPV11(
            input_dim=n_input_dim,
            hidden_dim=64,
            num_layers=2,
            n_groups=self.n_groups,
            n_min=n_min,
            n_max=n_max,
        ).to(self.device)

        # Meta-objective
        self.meta_loss_fn = OpticalPathMetaLoss(
            n_groups=self.n_groups,
            device=self.device,
        )

        # Per-parameter Snell state
        self.snell_state: Dict[int, SnellVelocityState] = {}
        self._init_snell_state()

        # Tracking
        self._phase = "exploration"
        self._transition_info = {}
        self._grok_info = {}

    def _init_snell_state(self):
        """Initialize per-parameter velocity state."""
        for group in self.param_groups:
            for param in group["params"]:
                param_id = id(param)
                self.snell_state[param_id] = SnellVelocityState(
                    param_shape=param.shape,
                    device=self.device,
                    ema_window=self.ema_window,
                )

    def step(self, loss_value: Optional[float] = None) -> Dict[str, Any]:
        """
        Perform optimization step with Snell v1.1 dynamics.
        """
        self.global_step += 1

        # Get loss
        actual_loss = loss_value if loss_value is not None else self._pending_loss
        if actual_loss is None:
            actual_loss = 0.0
        self._pending_loss = None

        # NaN guard
        if math.isnan(actual_loss) or math.isinf(actual_loss):
            self.base_optimizer.zero_grad(set_to_none=True)
            return {"global_step": self.global_step, "skipped": True, "reason": "nan_loss"}

        # === Transition Detection ===
        transition_detected = False
        if self.transition_detector is not None:
            self._transition_info = self.transition_detector.update(actual_loss)
            transition_detected = self._transition_info["transition_detected"]
            self._phase = self._transition_info["phase"]

        # === Grok Mode Detection ===
        if self.grok_detector is not None:
            self._grok_info = self.grok_detector.update(self.model)

        # === Compute Stats ===
        stats = self._compute_snell_stats()

        # === Update Coarse Context ===
        if transition_detected:
            self.coarse_manager.on_transition(stats, actual_loss)
            self._handle_transition()
        else:
            self.coarse_manager.update(stats, actual_loss)

        coarse_context = self.coarse_manager.get_context()

        # === Compute n(θ) with context ===
        stats_with_context = torch.cat([
            stats,
            coarse_context.unsqueeze(1)
        ], dim=1)

        with torch.no_grad():
            n_current = self.n_mlp(stats_with_context)

        # === Gradient Clipping ===
        if self.max_grad_norm > 0:
            grad_norm = _fused_clip_grad_norm_(
                self.model.parameters(), self.max_grad_norm
            )
            if torch.isnan(grad_norm) or torch.isinf(grad_norm):
                self.base_optimizer.zero_grad(set_to_none=True)
                return {"global_step": self.global_step, "skipped": True, "reason": "nan_gradient"}

        # === Apply Snell Updates ===
        step_norms = []
        with torch.no_grad():
            for group_idx, group in enumerate(self.param_groups):
                group_n = n_current[group_idx].item()

                for param in group["params"]:
                    if param.grad is None:
                        continue

                    param_id = id(param)
                    state = self.snell_state[param_id]
                    grad = param.grad

                    # Get dn/dt from state
                    dn_dt = state.get_dn_dt()

                    # Compute Snell blend weights
                    grad_weight, mom_weight = compute_snell_blend_weights(
                        momentum=state.velocity,
                        grad=grad,
                        dn_dt=dn_dt,
                        n_current=group_n,
                    )

                    # Velocity update
                    v = state.velocity
                    v_new = self.momentum_base * v + (1 - self.momentum_base) * grad

                    # Apply Snell direction blending
                    if v.norm() > 1e-8 and grad.norm() > 1e-8:
                        v_dir = F.normalize(v_new.flatten(), dim=0).view_as(v_new)
                        g_dir = F.normalize(grad.flatten(), dim=0).view_as(grad)
                        blended_dir = grad_weight * g_dir + mom_weight * v_dir
                        blended_dir = F.normalize(blended_dir.flatten(), dim=0).view_as(grad)
                        update = blended_dir * grad.norm()
                    else:
                        update = v_new

                    # Learning rate from n (slower in dense regions)
                    lr_mult = 1.0 / group_n
                    lr_mult = max(0.1, min(2.0, lr_mult))
                    effective_lr = self.base_lr * lr_mult

                    # Weight decay
                    if self.weight_decay > 0:
                        update = update + self.weight_decay * param

                    # Apply update
                    param.add_(update, alpha=-effective_lr)
                    step_norms.append(update.norm().item() * effective_lr)

                    # Update state
                    state.velocity = update.detach().clone()
                    state.update(group_n)

        # === Meta Update ===
        if self.mode == "simple" and self.global_step % self.meta_update_freq == 0:
            self._update_meta_v11(
                actual_loss,
                stats_with_context,
                step_norms,
            )

        # === Build Return Dict ===
        result = {
            "global_step": self.global_step,
            "n_current": n_current.clone(),
            "lr_multipliers": (1.0 / n_current).clamp(0.1, 2.0),
            "ema_loss": self.ema_loss.clone() if hasattr(self.ema_loss, 'clone') else self.ema_loss,
            "phase": self._phase,
            "transition_detected": transition_detected,
            "version": self.version,
        }

        if self._transition_info:
            result["d2L_dt2"] = self._transition_info.get("d2L_dt2", 0.0)
            result["d2L_dt2_zscore"] = self._transition_info.get("d2L_dt2_zscore", 0.0)

        if self._grok_info:
            result["in_grok_mode"] = self._grok_info.get("in_grok_mode", False)
            result["shedding_event"] = self._grok_info.get("shedding_event", False)
            result["active_param_ratio"] = self._grok_info.get("active_param_ratio", 1.0)

        return result

    def _handle_transition(self):
        """Handle phase transition event."""
        # Decay velocities (old momentum less relevant in new basin)
        velocity_decay = 0.5
        for state in self.snell_state.values():
            state.velocity *= velocity_decay
            state.n_history.clear()  # Clear history from old basin

    def _update_meta_v11(
        self,
        loss_value: float,
        stats_with_context: torch.Tensor,
        step_norms: List[float],
    ):
        """Update n_mlp via optical path meta-objective."""
        self.meta_optimizer.zero_grad()

        # Forward n_mlp with gradients
        n_pred = self.n_mlp(stats_with_context)

        # Compute meta-loss
        step_norms_tensor = torch.tensor(step_norms, device=self.device)
        mean_step_norm = step_norms_tensor.mean() if step_norms_tensor.numel() > 0 else torch.tensor(1.0)

        meta_loss = self.meta_loss_fn.compute(
            n_pred=n_pred,
            step_norms=mean_step_norm,
            current_loss=loss_value,
            d2L_dt2=self._transition_info.get("d2L_dt2", 0.0),
            in_transition=self._transition_info.get("in_transition", False),
        )

        meta_loss.backward()

        _fused_clip_grad_norm_(self.n_mlp.parameters(), max_norm=1.0)
        self._apply_meta_warmup()
        self.meta_optimizer.step()

        self.last_meta_loss = meta_loss.detach()
```

---

## Phase 7: CLI Arguments & Ablation Support

### 7.1 New Arguments for train_olympiad.py

```python
# Snell v1.1 arguments
parser.add_argument(
    "--snell-version",
    type=str,
    default="v1.1",
    choices=["v1.0", "v1.1"],
    help="SnellOptimizer version. v1.0=original, v1.1=fixed physics+transitions",
)
parser.add_argument(
    "--snell-ema-window",
    type=int,
    default=50,
    help="EMA window for dn/dt smoothing (empirically validated at 50)",
)
parser.add_argument(
    "--snell-transition-detector",
    action="store_true",
    default=True,
    help="Enable phase transition detection via d²L/dt²",
)
parser.add_argument(
    "--no-snell-transition-detector",
    action="store_false",
    dest="snell_transition_detector",
)
parser.add_argument(
    "--snell-transition-threshold",
    type=float,
    default=3.0,
    help="Z-score threshold for transition detection (default: 3.0)",
)
parser.add_argument(
    "--snell-grok-detector",
    action="store_true",
    default=True,
    help="Enable grok mode detection via gradient sparsity",
)
parser.add_argument(
    "--no-snell-grok-detector",
    action="store_false",
    dest="snell_grok_detector",
)
parser.add_argument(
    "--snell-coarse-interval",
    type=int,
    default=500,
    help="Steps between coarse context recomputation (default: 500)",
)
```

---

## Testing & Validation Plan

### Unit Tests

1. **TransitionDetector**: Feed synthetic loss curves with known spikes, verify detection
2. **SnellBlendWeights**: Verify physics direction (dense→gradient, sparse→momentum)
3. **OpticalPathMetaLoss**: Verify loss decreases when n*step decreases

### Integration Tests

1. **Basic training**: Run 1000 steps, verify no NaN/Inf
2. **Transition handling**: Inject artificial transition, verify velocity decay
3. **Grok detection**: Run on small grokking task, verify detection

### A/B Experiments

| Experiment | Baseline | Variant | Metric |
|------------|----------|---------|--------|
| Physics direction | v1.0 (wrong) | v1.1 (fixed) | Loss curve, grok time |
| Transition detection | disabled | enabled | Grok stability |
| EMA window | 25 | 50 | 100 | Signal interpretability |
| Coarse interval | 100 | 500 | 1000 | Transition accuracy |

---

## File Structure

```
src/titans_core/opt/
├── snell_optimizer.py          # v1.0 (existing)
├── snell_optimizer_v11.py      # v1.1 (new)
├── snell_components/
│   ├── __init__.py
│   ├── transition_detector.py
│   ├── grok_detector.py
│   ├── coarse_context.py
│   ├── snell_velocity.py
│   ├── blend_weights.py
│   └── meta_objective.py
└── __init__.py                 # Updated exports
```

---

## Implementation Order

| Order | Component | Depends On | Effort | Risk |
|-------|-----------|------------|--------|------|
| 1 | SnellVelocityState (v1.1) | - | Small | Low |
| 2 | compute_snell_blend_weights | - | Small | Medium |
| 3 | TransitionDetector | - | Medium | Low |
| 4 | GrokModeDetector | - | Medium | Low |
| 5 | CoarseContextManager | - | Medium | Low |
| 6 | OpticalPathMetaLoss | - | Medium | Medium |
| 7 | RefractiveIndexMLPV11 | - | Small | Low |
| 8 | SnellOptimizerV11.step() | 1-7 | Large | Medium |
| 9 | CLI arguments | 8 | Small | Low |
| 10 | Unit tests | 1-7 | Medium | Low |
| 11 | Integration tests | 8 | Medium | Low |

**Total estimated effort: 2-3 days**

---

## Open Questions

1. **Per-layer vs per-parameter n**: Current plan is per-group. Should we support per-parameter for finer control?

2. **Grok mode special handling**: When detected, should we change behavior beyond logging? (e.g., reduce momentum, increase gradient trust)

3. **Multi-scale n (Phase 2)**: Defer to v1.2 or include in v1.1?

4. **Checkpointing**: What Snell state needs to be saved/restored?
