#!/usr/bin/env python3
"""
Teacher-forced training loop.

One forward pass on ground-truth inputs, a weighted negative log-likelihood
(optionally with focal and margin terms for deterministic answer tokens), one
backward pass, one generator optimizer step. Gradient accumulation is supported
through ``accumulate_only`` plus ``zero_grad``/``step_optimizers``.

The Spec 01 cleanup removed the adversarial machinery this module used to
carry: a second network scoring teacher-forced against free-running samples, a
Gumbel-Softmax sampling pass, and the conditional two-optimizer update schedule.
What remains, and what every recent run actually used, is the teacher-forced
step plus the checkpoint I/O.

Contents:
    TeacherForcingConfig  training hyperparameters
    TrainingBatch         input_ids / target_ids / attention_mask
    TeacherForcingTrainer train_step, checkpoint save and load
    materialize_metrics   resolve deferred GPU tensors at logging time
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Sequence, Tuple
import os
import time

from .checkpoint_io import atomic_torch_save, load_training_checkpoint
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .token_weights import TokenWeighter


def materialize_metrics(metrics: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert tensor metrics to Python floats for logging/display.

    PERFORMANCE: Call this only when you actually need to log metrics (e.g., to wandb,
    console, or file). Avoid calling on every training step - batch up metrics and
    materialize only at logging intervals.

    This function synchronizes CPU-GPU, so calling it frequently will kill throughput.
    Typical usage pattern:

        # In training loop:
        metrics = trainer.train_step(batch)  # Returns tensors, no sync
        metrics_buffer.append(metrics)

        if step % log_every == 0:
            # Materialize only at logging time
            avg_metrics = average_metrics(metrics_buffer)
            log_metrics = materialize_metrics(avg_metrics)
            wandb.log(log_metrics)
            metrics_buffer.clear()

    Args:
        metrics: Dictionary that may contain torch.Tensor values

    Returns:
        New dictionary with all tensors converted to Python floats
    """
    materialized = {}
    for k, v in metrics.items():
        if torch.is_tensor(v):
            materialized[k] = v.item()
        else:
            materialized[k] = v
    return materialized


# ---------------------------------------------------------------------------
# Memory-efficient weighted cross-entropy
# ---------------------------------------------------------------------------
# The teacher-forcing NLL loss materializes an [B*T, V] fp32 log-softmax inside
# F.cross_entropy. At large (unmasked) vocab that is the peak allocation and OOMs
# the 5090: [32768, 13281] fp32 logits + softmax ≈ 3.5 GB, growing linearly with V
# (≈13 GB at the full 49,169 StarCoder2 vocab — no batch size saves that). This
# computes the SAME weighted-mean CE by streaming the vocab logits in row-chunks;
# a hand-written backward recomputes each chunk's softmax so nothing [N, V] is
# retained. Peak drops to O(chunk * V) in BOTH forward and backward. Numerically
# equal to the reference: per-row log-softmax is chunk-independent, only the scalar
# reduction order differs (~1e-6).

# Target elements (rows * V) per chunk tile. ~48M fp32 ≈ 190 MB/tile; the row-chunk
# shrinks as V grows so peak stays flat across vocab sizes. 0 => one tile (disabled).
_CE_CHUNK_ELEMS_DEFAULT = 48_000_000

# Spec 02 §7.2 puts every token of a tool record at 1.0 except padding. An
# ID-based TokenWeighter upweights digits and operators by id, which would
# upweight a tool body; tool rows need AnswerTokenWeighter (or no weighter).
_ID_WEIGHTER_TOOL_ERROR = (
    "tool-channel rows need AnswerTokenWeighter or no token weighter; an "
    "ID-based TokenWeighter would upweight program tokens (Spec 02 §7.2)"
)


def align_causal_labels(labels: torch.Tensor, ignore_index: int = -100) -> torch.Tensor:
    """Align next-token targets to full contiguous logits without copying logits."""
    aligned = torch.full_like(labels, ignore_index)
    aligned[..., :-1] = labels[..., 1:]
    return aligned


def align_causal_answer_mask(answer_mask: Optional[torch.Tensor]) -> Optional[torch.Tensor]:
    """``answer_mask`` shifted exactly as ``align_causal_labels`` shifts labels."""
    if answer_mask is None:
        return None
    aligned = torch.zeros_like(answer_mask, dtype=torch.bool)
    aligned[..., :-1] = answer_mask[..., 1:]
    return aligned


def _ce_chunk_rows(n_rows: int, vocab: int, elems: int) -> int:
    """Rows per tile so that rows*V ≈ `elems`; full batch in one tile if elems<=0."""
    if elems <= 0:
        return max(1, n_rows)
    return max(1, min(n_rows, elems // max(vocab, 1)))


class _ChunkedWeightedCE(torch.autograd.Function):
    """Weighted-mean cross-entropy with O(chunk*V) peak memory in fwd and bwd.

    Returns (loss, masked_ce_sum):
      loss          = inv_norm * Σ_i wm_i · CE_i           (differentiable)
      masked_ce_sum = Σ_i mask_i · CE_i                    (detached; for logging
                      the unweighted mean without a second pass)
    with CE_i = −log_softmax(logits_i)[label_i], wm = weight·mask, and
    inv_norm = 1/Σ wm. logits: [N, V]; labels/wm/mask: [N]. Matches
    F.cross_entropy(reduction='none') then the weighted mean, up to reduction order.
    """

    @staticmethod
    def forward(ctx, logits, labels, wm, mask, inv_norm, chunk):
        N = logits.shape[0]
        safe = labels.clamp_min(0)               # ignored rows → class 0 (wm/mask=0 there)
        weighted_sum = logits.new_zeros((), dtype=torch.float32)
        masked_sum = logits.new_zeros((), dtype=torch.float32)
        for s in range(0, N, chunk):
            e = min(s + chunk, N)
            logp = F.log_softmax(logits[s:e].float(), dim=-1)          # [c, V] fp32
            ce = -logp.gather(1, safe[s:e, None]).squeeze(1)           # [c]
            weighted_sum = weighted_sum + torch.dot(ce, wm[s:e].float())
            masked_sum = masked_sum + torch.dot(ce, mask[s:e].float())
        loss = weighted_sum * inv_norm
        ctx.save_for_backward(logits, safe, wm)
        ctx.inv_norm = inv_norm
        ctx.chunk = chunk
        ctx.mark_non_differentiable(masked_sum)
        return loss, masked_sum

    @staticmethod
    def backward(ctx, grad_loss, _grad_masked_sum):
        logits, safe, wm = ctx.saved_tensors
        chunk = ctx.chunk
        go = grad_loss * ctx.inv_norm                                  # scalar fp32
        grad = torch.empty_like(logits)
        N = logits.shape[0]
        for s in range(0, N, chunk):
            e = min(s + chunk, N)
            p = F.softmax(logits[s:e].float(), dim=-1)                 # [c, V]
            p.scatter_add_(1, safe[s:e, None], p.new_full((e - s, 1), -1.0))  # softmax − onehot
            p.mul_((wm[s:e].float() * go).unsqueeze(1))
            grad[s:e] = p.to(logits.dtype)
        return grad, None, None, None, None, None


@dataclass
class TeacherForcingConfig:
    """Configuration for teacher-forced training."""

    # Kept so an old checkpoint's pickled config still carries a meaning. Teacher
    # forcing is the only mode, and a true value is rejected at startup.
    enabled: bool = False

    # Gradient clipping
    max_grad_norm: float = 1.0

    # Memory-efficient weighted-NLL: stream the vocab logits in row-tiles of
    # ~this many elements (rows*V) so the [B*T, V] fp32 softmax is never fully
    # materialized. Caps peak loss memory regardless of vocab size. 0 = a single
    # tile (whole batch at once; same forward peak as plain cross-entropy, but the
    # hand-written backward still avoids retaining the softmax).
    ce_chunk_elems: int = _CE_CHUNK_ELEMS_DEFAULT

    # Sharp logits mode: focal loss + margin loss
    # Penalizes confident wrong predictions more heavily for deterministic tasks
    sharp_logits: bool = False
    focal_gamma: float = 2.0  # Focal loss: -((1 - p_correct)^gamma) * log(p_correct)
    margin: float = 1.0       # Correct logit must beat max wrong by this margin
    margin_lambda: float = 0.1  # Weight for margin loss term


@dataclass
class TrainingBatch:
    """A batch of training data.

    ``loss_scale`` is set only by token-budget batching. The step loss is a
    weighted token mean over the batch, so a batch with few real tokens would
    give each of them a large weight. The batcher sets
    ``loss_scale = W_batch / mean W over its window`` (W = the loss
    normalizer mass, see ``TeacherForcingTrainer.loss_mass_fn``), and the
    backward pass uses ``loss * loss_scale = sum(w * CE) / mean W``: every
    token of the window gets the same weight. Logged losses stay unscaled.
    """
    input_ids: torch.Tensor       # [B, T]
    target_ids: torch.Tensor      # [B, T] (usually same as input_ids for LM)
    attention_mask: Optional[torch.Tensor] = None
    loss_scale: Optional[float] = None
    # bool [B], True for a tool-channel row (Spec 02 §7.2): its <|A|> content
    # weighs 1.0, not answer_weight. None when tool variants are off.
    tool_rows: Optional[torch.Tensor] = None
    # bool [B, T] aligned with input_ids/target_ids: the boxed answer content
    # of each row (think_boxed record format). None in the <|A|> formats.
    answer_mask: Optional[torch.Tensor] = None

    @property
    def batch_size(self) -> int:
        return self.input_ids.shape[0]

    @property
    def seq_len(self) -> int:
        return self.input_ids.shape[1]


class TeacherForcingTrainer:
    """
    Teacher-forced trainer.

    One forward pass on ground-truth inputs, a weighted NLL (with optional focal
    and margin terms), backward, and a generator optimizer step. Gradient
    accumulation is available through `accumulate_only`.

    Args:
        config: TeacherForcingConfig with training hyperparameters
        generator: the model
        gen_optimizer: optimizer for the generator
        vocab_mask: optional vocabulary mask, used by callers during generation
        grad_scaler: optional GradScaler (unused under bf16, kept for fp16 callers)
        token_weighter: optional per-token loss weighting

    Example:
        >>> trainer = TeacherForcingTrainer(
        ...     config=TeacherForcingConfig(),
        ...     generator=model,
        ...     gen_optimizer=gen_opt,
        ... )
        >>> metrics = trainer.train_step(batch)
    """

    def __init__(
        self,
        config: TeacherForcingConfig,
        generator: nn.Module,
        gen_optimizer: torch.optim.Optimizer,
        vocab_mask: Optional[torch.Tensor] = None,
        grad_scaler: Optional[torch.amp.GradScaler] = None,
        token_weighter: Optional["TokenWeighter"] = None,
    ):
        self.config = config
        self.generator = generator
        self.gen_optimizer = gen_optimizer
        self.vocab_mask = vocab_mask
        self.grad_scaler = grad_scaler
        self.token_weighter = token_weighter

        # Row-tile budget for the memory-efficient weighted-NLL loss. getattr keeps
        # old pickled configs (no field) working — falls back to the module default.
        self._ce_chunk_elems = int(getattr(config, "ce_chunk_elems", _CE_CHUNK_ELEMS_DEFAULT))

        # Step counter
        self.global_step = 0

        # Device tracking
        self._device = None

    def set_vocab_mask(self, vocab_mask: torch.Tensor) -> None:
        """
        Set or update the vocabulary mask for constrained training.

        Args:
            vocab_mask: Boolean tensor [vocab_size] where True = token allowed
        """
        self.vocab_mask = vocab_mask
        if vocab_mask is not None:
            allowed = vocab_mask.sum().item()
            total = vocab_mask.numel()
            print(f"[*] Vocab mask set: {allowed}/{total} tokens allowed ({100*allowed/total:.1f}%)")

    def set_token_weighter(self, token_weighter: "TokenWeighter") -> None:
        """
        Set or update the token weighter for per-token loss weighting.

        Args:
            token_weighter: TokenWeighter instance for per-token loss weights
        """
        self.token_weighter = token_weighter
        if token_weighter is not None:
            print(f"[*] Token weighter set: {token_weighter}")

    def loss_mass_fn(self) -> Callable[..., float]:
        """CPU function: one record's share of the step-loss denominator.

        Returns ``f(labels_1d, tool=False, answer_mask=None) -> float`` equal to that record's row of the
        normalizer in ``_compute_weighted_nll_loss`` (``sum(weight * mask)``
        over next-token targets), or of the model's plain CE mean (count of
        supervised targets) when no weighter is set. Summed over a batch it is
        the batch's normalizer. The token-budget batcher calls it on the loader
        thread, so it never touches the GPU: an id-weight table is copied to
        the CPU once, here. Build it after ``set_token_weighter``.

        ``tool=True`` weighs a tool-channel record the way the step loss does
        (answer content at 1.0, see ``_compute_weighted_nll_loss``).
        """
        from .answer_weighter import AnswerTokenWeighter

        weighter = self.token_weighter
        if weighter is None:
            def mass(labels: torch.Tensor, tool: bool = False, answer_mask: Optional[torch.Tensor] = None) -> float:
                shifted = align_causal_labels(labels.reshape(1, -1))
                return float((shifted != -100).sum().item())
            return mass
        if isinstance(weighter, AnswerTokenWeighter):
            tool_row = torch.ones(1, dtype=torch.bool)

            def mass(labels: torch.Tensor, tool: bool = False, answer_mask: Optional[torch.Tensor] = None) -> float:
                shifted = align_causal_labels(labels.reshape(1, -1))
                spans = {}
                if answer_mask is not None:
                    spans["answer_mask"] = align_causal_answer_mask(answer_mask.reshape(1, -1))
                weights = weighter.get_weights_for_batch(
                    None, shifted, tool_rows=tool_row if tool else None, **spans
                )
                return float(weights.sum().item())
            return mass
        table = weighter.weight_tensor.detach().to("cpu", copy=True)
        vocab = int(table.shape[0])

        def mass(labels: torch.Tensor, tool: bool = False, answer_mask: Optional[torch.Tensor] = None) -> float:
            if tool:
                raise ValueError(_ID_WEIGHTER_TOOL_ERROR)
            shifted = align_causal_labels(labels.reshape(1, -1))
            valid = (shifted >= 0) & (shifted < vocab)
            return float(table[shifted.clamp(0, vocab - 1)][valid].sum().item())
        return mass

    def _compute_focal_loss(
        self,
        logits: torch.Tensor,
        labels: torch.Tensor,
        gamma: float,
        ignore_index: int = -100,
    ) -> torch.Tensor:
        """
        Compute focal loss for a batch of logits and labels.

        Focal loss: -((1 - p_correct)^gamma) * log(p_correct)

        This down-weights easy examples (high p_correct) and amplifies hard ones
        (low p_correct), making the model focus on difficult predictions.

        Args:
            logits: [B*T, V] flattened logits
            labels: [B*T] flattened labels
            gamma: Focusing parameter (typically 2.0)
            ignore_index: Label value to ignore

        Returns:
            Per-token focal loss [B*T] with ignored positions set to 0
        """
        # Compute softmax probabilities
        probs = F.softmax(logits, dim=-1)

        # Get probability of correct class for each position
        # labels might contain ignore_index, so we need to handle that
        valid_mask = (labels != ignore_index)

        # For invalid positions, use a dummy label (0) to avoid index errors
        safe_labels = labels.clone()
        safe_labels[~valid_mask] = 0

        # Gather probability of correct class: [B*T]
        p_correct = probs.gather(-1, safe_labels.unsqueeze(-1)).squeeze(-1)

        # Clamp to avoid log(0)
        p_correct = torch.clamp(p_correct, min=1e-8, max=1.0 - 1e-8)

        # Focal loss: -((1 - p_correct)^gamma) * log(p_correct)
        focal_weight = (1 - p_correct) ** gamma
        focal_loss = -focal_weight * torch.log(p_correct)

        # Zero out ignored positions
        focal_loss = focal_loss * valid_mask.float()

        return focal_loss

    def _compute_margin_loss(
        self,
        logits: torch.Tensor,
        labels: torch.Tensor,
        margin: float,
        ignore_index: int = -100,
    ) -> torch.Tensor:
        """
        Compute margin loss requiring correct logit to beat max wrong logit by margin.

        margin_violation = relu(margin - (correct_logit - max_wrong_logit))

        This ensures the model is not just "right" but confidently right with
        a clear separation from wrong options.

        Args:
            logits: [B*T, V] flattened logits
            labels: [B*T] flattened labels
            margin: Required margin between correct and max wrong logit
            ignore_index: Label value to ignore

        Returns:
            Per-token margin loss [B*T] with ignored positions set to 0
        """
        valid_mask = (labels != ignore_index)

        # For invalid positions, use a dummy label (0) to avoid index errors
        safe_labels = labels.clone()
        safe_labels[~valid_mask] = 0

        # Get correct logit: [B*T]
        correct_logit = logits.gather(-1, safe_labels.unsqueeze(-1)).squeeze(-1)

        # Mask out correct token to find max wrong logit
        # Create a copy and set correct position to -inf
        wrong_logits = logits.clone()
        wrong_logits.scatter_(-1, safe_labels.unsqueeze(-1), float('-inf'))

        # Max wrong logit: [B*T]
        max_wrong_logit = wrong_logits.max(-1).values

        # Margin violation: penalize if correct doesn't beat wrong by margin
        margin_violation = F.relu(margin - (correct_logit - max_wrong_logit))

        # Zero out ignored positions
        margin_violation = margin_violation * valid_mask.float()

        return margin_violation

    def _compute_weighted_nll_loss(
        self,
        logits: torch.Tensor,
        labels: torch.Tensor,
        ignore_index: int = -100,
        input_ids: Optional[torch.Tensor] = None,
        tool_rows: Optional[torch.Tensor] = None,
        answer_mask: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, Dict[str, float]]:
        """
        Compute NLL loss with optional per-token weighting.

        Supports two weighting modes:
        1. AnswerTokenWeighter: Context-aware, weights answer tokens higher
        2. TokenWeighter: ID-based, weights specific token IDs (digits, operators)

        Also supports sharp_logits mode (focal loss + margin loss) when enabled
        in the config. This penalizes confident wrong predictions more heavily.

        Args:
            logits: Model output logits [B, T, V]
            labels: Target labels [B, T]
            ignore_index: Label value to ignore (default -100)
            input_ids: Input token IDs [B, T] (for context-aware weighting)
            tool_rows: bool [B] when tool variants are on (Spec 02 §7.2);
                selects the answer weight per row. Needs AnswerTokenWeighter
                or no weighter; an ID-based TokenWeighter raises.
            answer_mask: bool [B, T] aligned with ``labels`` (think_boxed
                record format): the answer positions. Needs an
                AnswerTokenWeighter with ``answer_span='offsets'``.

        Returns:
            Tuple of (loss_tensor, stats_dict)
                loss_tensor: Scalar loss
                stats_dict: Dict with weighting statistics
        """
        # Flatten for cross-entropy
        # MORPH slices padded logits back to the batch's dynamic sequence
        # length. That slice is often non-contiguous, so flattening must honor
        # arbitrary strides instead of assuming view-compatible storage.
        logits_flat = logits.reshape(-1, logits.size(-1))
        labels_flat = labels.reshape(-1)

        stats = {}

        # Check if sharp_logits mode is enabled
        use_sharp_logits = getattr(self.config, 'sharp_logits', False)

        if self.token_weighter is None:
            if use_sharp_logits:
                # Sharp logits mode: focal loss + margin loss
                focal_loss = self._compute_focal_loss(
                    logits_flat, labels_flat,
                    gamma=self.config.focal_gamma,
                    ignore_index=ignore_index
                )
                margin_loss = self._compute_margin_loss(
                    logits_flat, labels_flat,
                    margin=self.config.margin,
                    ignore_index=ignore_index
                )

                # Compute means over valid tokens
                valid_mask = (labels_flat != ignore_index).float()
                valid_count = valid_mask.sum()

                if valid_count > 0:
                    focal_ce = (focal_loss * valid_mask).sum() / valid_count
                    margin_term = (margin_loss * valid_mask).sum() / valid_count
                else:
                    focal_ce = focal_loss.sum()
                    margin_term = margin_loss.sum()

                # Combined loss
                loss = focal_ce + self.config.margin_lambda * margin_term

                # Log components (keep as detached tensors - materialized at log time)
                stats['focal_ce'] = focal_ce.detach()
                stats['margin_loss'] = margin_term.detach()
            else:
                # Standard cross-entropy (no weighting)
                loss = F.cross_entropy(
                    logits_flat,
                    labels_flat,
                    ignore_index=ignore_index,
                    reduction='mean'
                )
            return loss, stats

        # Check if this is an AnswerTokenWeighter (context-aware)
        from .answer_weighter import AnswerTokenWeighter
        is_answer_weighter = isinstance(self.token_weighter, AnswerTokenWeighter)
        if tool_rows is not None and not is_answer_weighter:
            raise ValueError(_ID_WEIGHTER_TOOL_ERROR)
        if answer_mask is not None and not is_answer_weighter:
            raise ValueError(
                "answer_mask (think_boxed records) needs AnswerTokenWeighter(answer_span='offsets')"
            )
        spans = {} if answer_mask is None else {"answer_mask": answer_mask}

        # Per-token weights are independent of the logits — compute them once
        # (both paths use them; the chunked path needs the weights up front).
        if is_answer_weighter:
            # Context-aware weighting: get weights based on position in sequence
            weights = self.token_weighter.get_weights_for_batch(
                input_ids, labels, ignore_index, tool_rows=tool_rows, **spans
            )
            # Answer token statistics (reuse weights to avoid recomputation)
            answer_stats = self.token_weighter.get_answer_token_stats(
                labels, ignore_index, weights=weights, tool_rows=tool_rows, **spans
            )
            stats['answer_tokens'] = answer_stats['answer_tokens']
            stats['answer_pct'] = answer_stats['answer_pct']
        else:
            # ID-based weighting: get weights based on token ID
            weights = self.token_weighter.get_weights_for_ids(labels)

        weights_flat = weights.view(-1)
        mask = (labels_flat != ignore_index).float()
        mask_sum = mask.sum()

        if use_sharp_logits:
            # Sharp logits mode: focal loss + margin loss (materializes per-token).
            focal_loss = self._compute_focal_loss(
                logits_flat, labels_flat,
                gamma=self.config.focal_gamma, ignore_index=ignore_index,
            ).view_as(labels)
            margin_loss = self._compute_margin_loss(
                logits_flat, labels_flat,
                margin=self.config.margin, ignore_index=ignore_index,
            ).view_as(labels)
            loss_per_token_flat = (focal_loss + self.config.margin_lambda * margin_loss).view(-1)

            stats['loss_unweighted'] = ((loss_per_token_flat * mask).sum() / mask_sum).detach()
            weighted_loss = loss_per_token_flat * weights_flat * mask
            normalizer = (weights_flat * mask).sum()
            loss = weighted_loss.sum() / normalizer if normalizer > 0 else weighted_loss.sum()
        else:
            # Memory-efficient chunked weighted cross-entropy: never materializes
            # the full [B*T, V] softmax, so peak loss memory is O(chunk*V) instead
            # of O(B*T*V) — the fix for large/unmasked-vocab OOM. Same weighted mean
            # as F.cross_entropy(reduction='none') up to scalar reduction order.
            wm = weights_flat * mask
            normalizer = wm.sum()
            if normalizer > 0:
                chunk = _ce_chunk_rows(logits_flat.shape[0], logits_flat.shape[1], self._ce_chunk_elems)
                loss, ce_masked_sum = _ChunkedWeightedCE.apply(
                    logits_flat, labels_flat, wm, mask, 1.0 / normalizer, chunk
                )
                stats['loss_unweighted'] = (
                    (ce_masked_sum / mask_sum).detach() if mask_sum > 0 else ce_masked_sum.detach()
                )
            else:
                loss = logits_flat.sum() * 0.0  # degenerate all-masked batch → 0, graph-connected
                stats['loss_unweighted'] = loss.detach()

        stats['loss_weighted'] = loss.detach()
        # weight_mean is a logging-only diagnostic. The previous form,
        # weights_flat[mask.bool()].mean(), does a boolean index -> variable
        # length output -> a forced GPU->CPU sync every step. normalizer is
        # sum(weights_flat*mask) and mask_sum is the valid-token count, both
        # already materialized, so normalizer/mask_sum is the same masked mean
        # with no sync (differs at most in last-ULP reduction order; never
        # touches loss/grad).
        stats['weight_mean'] = (normalizer / mask_sum).detach() if mask_sum > 0 else 1.0

        # Log focal/margin components if using sharp_logits
        if use_sharp_logits:
            # Compute separate focal and margin means for logging
            focal_loss_flat = focal_loss.view(-1)
            margin_loss_flat = margin_loss.view(-1)

            if mask.sum() > 0:
                focal_mean = (focal_loss_flat * mask).sum() / mask.sum()
                margin_mean = (margin_loss_flat * mask).sum() / mask.sum()
                stats['focal_ce'] = focal_mean.detach()
                stats['margin_loss'] = margin_mean.detach()

        return loss, stats

    @property
    def device(self) -> torch.device:
        """Get the device of the generator."""
        if self._device is None:
            self._device = next(self.generator.parameters()).device
        return self._device

    def zero_grad(self) -> None:
        """
        Zero generator gradients.

        Call this at the START of a gradient accumulation cycle (before the first
        accumulating step). This ensures gradients from the previous optimizer
        step are cleared before accumulation begins.
        """
        self.gen_optimizer.zero_grad(set_to_none=True)

    def step_optimizers(self, update_gen: bool = True) -> Tuple[float, Optional[Dict[str, Any]]]:
        """
        Step the generator optimizer and clip gradients after accumulation.

        Call this at the END of a gradient accumulation cycle (after the last
        accumulating step). This applies the accumulated gradients.

        Args:
            update_gen: Whether to step the generator optimizer

        Returns:
            Tuple of (gen_grad_norm, gen_step_info). gen_step_info is whatever
            the optimizer's step() returned, or None.
        """
        gen_grad_norm = 0.0
        gen_step_info = None

        if update_gen:
            if self.grad_scaler is not None:
                self.grad_scaler.unscale_(self.gen_optimizer)
            gen_grad_norm = torch.nn.utils.clip_grad_norm_(
                self.generator.parameters(),
                self.config.max_grad_norm
            ).item()
            if self.grad_scaler is not None:
                # GradScaler.step() doesn't return the optimizer's step() return
                # value. Neither optimizer gen_optimizer can be (AdamW,
                # AdEMAMixB1Zero) exposes a step-info accessor, so gen_step_info
                # stays None on this path.
                self.grad_scaler.step(self.gen_optimizer)
            else:
                gen_step_info = self.gen_optimizer.step()

        if self.grad_scaler is not None:
            self.grad_scaler.update()

        return gen_grad_norm, gen_step_info

    def _prof_inner_step(self, batch, use_amp):
        """Minimal fwd+loss+bwd+step replica for the env-gated profiler path."""
        self.gen_optimizer.zero_grad(set_to_none=True)
        amp_ctx = torch.amp.autocast('cuda', dtype=torch.bfloat16) if use_amp \
            else torch.enable_grad()
        with amp_ctx:
            output_tf, _ = self.generator.forward_with_hidden_states(
                input_ids=batch.input_ids, labels=batch.target_ids)
            logits_tf = output_tf["logits"]
            loss, _ = self._compute_weighted_nll_loss(
                logits_tf[..., :-1, :].contiguous(),
                batch.target_ids[..., 1:].contiguous(),
                input_ids=batch.input_ids[..., :-1].contiguous(),
                tool_rows=batch.tool_rows,
                answer_mask=(
                    None if batch.answer_mask is None
                    else batch.answer_mask[..., 1:].contiguous()
                ),
            ) if self.token_weighter is not None else (output_tf["loss"], None)
        if batch.loss_scale is not None:
            loss = loss * batch.loss_scale
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.generator.parameters(), self.config.max_grad_norm)
        self.gen_optimizer.step()

    def train_step(
        self,
        batch: TrainingBatch,
        use_amp: bool = False,
        accumulate_only: bool = False,
    ) -> Dict[str, Any]:
        """
        Single teacher-forced training step.

        Args:
            batch: TrainingBatch with input_ids and target_ids
            use_amp: Whether to use automatic mixed precision
            accumulate_only: If True, compute gradients but don't step optimizer
                (for gradient accumulation). Caller is responsible for calling
                optimizer.step() and zero_grad() when accumulation is complete.

        Returns:
            Dictionary with training metrics:
                - loss_nll: NLL loss on teacher-forced logits
                - loss_gen: Total generator loss (loss_nll plus any
                  focal/margin terms)
                - samples_per_sec: Throughput
        """
        start_time = time.time()
        # Env-gated torch profiler (OLYMPIAD_TORCH_PROF=1): profiles steps 25-27
        # and prints top ops by CUDA and CPU time, then exits. Diagnostic only.
        if os.environ.get("OLYMPIAD_TORCH_PROF") == "1" and self.global_step == 25:
            from torch.profiler import profile, ProfilerActivity
            with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as _prof_ctx:
                for _ in range(3):
                    self._prof_inner_step(batch, use_amp)
            print(_prof_ctx.key_averages().table(
                sort_by="self_cuda_time_total", row_limit=14), flush=True)
            print(_prof_ctx.key_averages().table(
                sort_by="self_cpu_time_total", row_limit=14), flush=True)
            raise SystemExit(0)
        # Env-gated per-phase timing (OLYMPIAD_STEP_TIMING=1): CUDA-event splits
        # printed every 10 steps. Zero overhead when unset.
        _timing = os.environ.get("OLYMPIAD_STEP_TIMING") == "1"
        if _timing:
            torch.cuda.synchronize()
            _t_marks = {"t0": time.perf_counter()}

            def _mark(name):
                torch.cuda.synchronize()
                _t_marks[name] = time.perf_counter()
        else:
            def _mark(name):
                pass
        self.generator.train()
        update_gen = True
        _mark("setup")

        # Use AMP context if enabled
        amp_context = torch.amp.autocast('cuda', dtype=torch.bfloat16) if use_amp else torch.enable_grad()

        with amp_context:
            # =========================================================
            # 1. Teacher-forced pass
            # =========================================================
            # PERFORMANCE: forward_with_hidden_states() forces the generator to
            # capture an extra [B,T,d] activation via a forward hook on
            # final_norm (see model wrappers, e.g. morph_seed_wrapper.py) even
            # when nothing downstream consumes it. Calling it unconditionally
            # here was suspected as the source of a measured 640 vs 2146
            # samples/s compiled-mode regression (hook -> dynamo graph break at
            # every step) -- direct A/B microbenchmarking of
            # forward_with_hidden_states() vs plain forward() with the hook
            # attached, batch=64/seq=64 compiled, showed NO measurable
            # difference (~1630-1650 samples/s either way), so that hypothesis
            # was WRONG; the real regression traced to a cuDNN v8-API env var
            # forcing a slow grouped-conv fallback (fixed in
            # morph_seed_wrapper.py, see the TORCH_CUDNN_V8_API_DISABLED
            # comment there). This skip is kept anyway as legitimate hygiene --
            # no reason to materialize and retain an unused activation/hook
            # side effect every step -- but it is NOT the fix for the
            # regression that motivated this investigation.
            #
            # The hidden states this used to capture fed one consumer: an
            # `update_residual_stats` hook on the Lagrangian optimizer, which
            # Spec 01 deleted. Neither optimizer we can construct now
            # (torch.optim.AdamW, morph AdEMAMixB1Zero) defines that method, so
            # the capture branch and the stats block behind it were unreachable
            # and are gone. The plain forward is the only path.
            #
            # Weighted CE below owns the loss computation. Passing labels here
            # would make the wrapper allocate a second full-vocabulary CE tensor
            # and then discard its scalar result.
            forward_labels = None if self.token_weighter is not None else batch.target_ids
            output_tf = self.generator(
                input_ids=batch.input_ids,
                labels=forward_labels,
            )
            _mark("forward")

            # NLL loss from teacher forcing
            # Note: vocab_mask is NOT applied to training loss - the model learns
            # to predict all tokens (including words). The vocab_mask is only used
            # to constrain generation during free-running pass and inference.
            #
            # If token_weighter is set, compute weighted loss from logits
            # Otherwise, use the pre-computed loss from forward pass
            weight_stats = {}  # Initialize (will be added to metrics later)
            if self.token_weighter is not None:
                # Standard causal LM shift without copying [B,T-1,V]. Align the
                # shifted labels onto the already-contiguous [B,T,V] logits and
                # ignore each final row. The chunked CE then flattens by view.
                logits_tf = output_tf["logits"]
                shift_labels = align_causal_labels(batch.target_ids)
                loss_nll, weight_stats = self._compute_weighted_nll_loss(
                    logits_tf, shift_labels, input_ids=batch.input_ids,
                    tool_rows=batch.tool_rows,
                    answer_mask=align_causal_answer_mask(batch.answer_mask),
                )
                # Add memory loss for neural memory models (outer-loop W_K/W_V training)
                # Scale by memory_loss_weight (default 0.1) to prevent gradient feedback loop
                if "memory_loss" in output_tf:
                    mlw = getattr(self.generator.config, 'memory_loss_weight', 0.1) if hasattr(self.generator, 'config') else 0.1
                    loss_nll = loss_nll + mlw * output_tf["memory_loss"]
            else:
                loss_nll = output_tf.get("loss", torch.tensor(0.0, device=self.device))

            loss_gen = loss_nll
            update_gen = True

        # =========================================================
        # 6. Backward passes with conditional updates
        # =========================================================
        # CRITICAL FIX: We NEVER need retain_graph=True here because:
        # GRADIENT ACCUMULATION:
        # When accumulate_only=True, we only compute gradients (backward) but don't
        # call optimizer.step() or zero_grad(). Gradients accumulate across calls.
        # The caller is responsible for:
        #   1. Calling trainer.zero_grad() at the START of each accumulation cycle
        #   2. Calling trainer.step_optimizers() at the END of each accumulation cycle
        # =========================================================
        gen_grad_norm = 0.0
        gen_step_info = None

        # NaN GUARD: Skip backward entirely if loss has NaN/Inf.
        # Running backward with NaN loss corrupts Adam optimizer state
        # (momentum/variance buffers get NaN), permanently damaging the model.
        if torch.isnan(loss_gen) or torch.isinf(loss_gen):
            if not hasattr(self, '_nan_loss_count'):
                self._nan_loss_count = 0
            self._nan_loss_count += 1
            if self._nan_loss_count <= 5 or self._nan_loss_count % 100 == 0:
                print(f"[NaN Loss Guard] step={self.global_step}, count={self._nan_loss_count}: "
                      f"loss_gen={loss_gen.item()}, skipping backward to protect optimizer state")
            self.global_step += 1
            return {
                "loss_gen": torch.tensor(0.0, device=self.device),
                "gen_grad_norm": 0.0,
                "update_gen": False,
                "global_step": self.global_step,
                "nan_skipped": True,
            }

        # Token-budget batching: backward on sum(w * CE) / mean-W-of-window
        # (see TrainingBatch.loss_scale). Metrics below keep the unscaled loss,
        # so graduation and logging read the same per-token mean as before.
        loss_backward = loss_gen if batch.loss_scale is None else loss_gen * batch.loss_scale

        if accumulate_only:
            # ACCUMULATION MODE: Only backward, no zero_grad, no clip, no step
            # Caller handles zero_grad at cycle start and step_optimizers at cycle end
            if update_gen:
                if self.grad_scaler is not None:
                    self.grad_scaler.scale(loss_backward).backward()
                else:
                    loss_backward.backward()

        else:
            # STANDARD MODE: Full zero_grad -> backward -> clip -> step cycle
            if update_gen:
                self.gen_optimizer.zero_grad(set_to_none=True)

                if self.grad_scaler is not None:
                    self.grad_scaler.scale(loss_backward).backward()
                    self.grad_scaler.unscale_(self.gen_optimizer)
                    gen_grad_norm = torch.nn.utils.clip_grad_norm_(
                        self.generator.parameters(),
                        self.config.max_grad_norm
                    )  # Keep as tensor - materialized at log time
                    self.grad_scaler.step(self.gen_optimizer)
                else:
                    _mark("loss")
                    loss_backward.backward()
                    _mark("backward")
                    gen_grad_norm = torch.nn.utils.clip_grad_norm_(
                        self.generator.parameters(),
                        self.config.max_grad_norm
                    )  # Keep as tensor - materialized at log time
                    gen_step_info = self.gen_optimizer.step()
                if _timing:
                    _mark("optim")
                    _ks = list(_t_marks)
                    _splits = " ".join(
                        f"{_ks[i]}={( _t_marks[_ks[i]] - _t_marks[_ks[i-1]] )*1000:.0f}ms"
                        for i in range(1, len(_ks)))
                    print(f"[timing] step={self.global_step} {_splits} "
                          f"total={(_t_marks[_ks[-1]] - _t_marks['t0'])*1000:.0f}ms",
                          flush=True)

            # Only update grad_scaler when not accumulating
            if self.grad_scaler is not None:
                self.grad_scaler.update()

        # Increment step counter
        self.global_step += 1

        # Compute throughput
        elapsed = time.time() - start_time
        samples_per_sec = batch.batch_size / elapsed if elapsed > 0 else 0

        # PERFORMANCE: Keep loss tensors as-is to avoid CPU-GPU sync on every step.
        # Caller should use materialize_metrics() when actually logging.
        metrics = {
            "loss_nll": loss_nll.detach(),  # Keep as tensor, detach from graph
            "loss_gen": loss_gen.detach() if isinstance(loss_gen, torch.Tensor) else loss_gen,
            "update_gen": update_gen,
            "samples_per_sec": samples_per_sec,
            "global_step": self.global_step,
            "grad_norm_gen": gen_grad_norm,
            "forcing_mode": "teacher",
        }
        if batch.loss_scale is not None:
            metrics["loss_scale"] = float(batch.loss_scale)

        # Add weight stats if available (from answer token weighting)
        for key, val in weight_stats.items():
            metrics[f"weight/{key}"] = val

        # Add optimizer step info (contains lr_multipliers for DeepNestedOptimizer)
        if gen_step_info is not None:
            metrics["gen_step_info"] = gen_step_info

        return metrics

    def save_checkpoint(
        self,
        path: str,
        extra_state: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Save training checkpoint.

        Args:
            path: Path to save checkpoint
            extra_state: Additional state to save
        """
        checkpoint = {
            "generator_state_dict": self.generator.state_dict(),
            "gen_optimizer_state_dict": self.gen_optimizer.state_dict(),
            "global_step": self.global_step,
            "config": self.config,
        }

        if self.grad_scaler is not None:
            checkpoint["grad_scaler_state_dict"] = self.grad_scaler.state_dict()

        if extra_state is not None:
            checkpoint.update(extra_state)

        atomic_torch_save(checkpoint, path)

    def load_checkpoint(
        self,
        path: str,
        load_optimizer: bool = True,
        runtime_optimizer_name: str | None = None,
        optimizer_resume_policy: str = "strict",
        runtime_compact_vocab_size: int | None = None,
        runtime_vocab_table_keys: Sequence[str] | None = None,
        runtime_vocab_init: str = "mean",
    ) -> Dict[str, Any]:
        """
        Load training checkpoint.

        Args:
            path: Path to checkpoint
            load_optimizer: Whether to load optimizer states
            runtime_optimizer_name: Configured generator optimizer identity.
            optimizer_resume_policy: ``strict`` requires compatible serialized
                optimizer state; ``fresh`` explicitly discards generator
                optimizer state while retaining model/global-step state.
            runtime_compact_vocab_size: Optional target compact vocab size for
                forward-only runtime map upgrades. Expansion is in-memory only;
                the source checkpoint file is never written.
            runtime_vocab_table_keys: Explicit generator state keys to expand.
                If omitted while ``runtime_compact_vocab_size`` is set, the
                MORPH seed compact-vocab table keys are used.
            runtime_vocab_init: Initialization for appended rows.

        Returns:
            Extra state from checkpoint (if any)
        """
        # Shared safe reader: allowlists this module's config class and nothing
        # else, and turns a pre-rename checkpoint into an error that names the
        # migration script. This file deliberately never spells the old class
        # path; only the migration script does.
        checkpoint = load_training_checkpoint(path, map_location=self.device)

        optimizer_resume_policy = str(optimizer_resume_policy).lower()
        if optimizer_resume_policy not in {"strict", "fresh"}:
            raise ValueError(
                "optimizer_resume_policy must be 'strict' or 'fresh', got "
                f"{optimizer_resume_policy!r}"
            )

        if runtime_compact_vocab_size is not None:
            from olympiad_data.vocab.compact_extend import (
                MORPH_SEED_VOCAB_TABLES,
                expand_compact_checkpoint_state_in_memory,
            )

            vocab_table_keys = tuple(runtime_vocab_table_keys or MORPH_SEED_VOCAB_TABLES)
            state_dict = checkpoint.get("generator_state_dict")
            if not isinstance(state_dict, dict):
                raise ValueError("checkpoint is missing generator_state_dict for runtime vocab expansion")
            old_vocab_size = _infer_checkpoint_vocab_size(state_dict, vocab_table_keys)
            target_vocab_size = int(runtime_compact_vocab_size)
            if target_vocab_size < old_vocab_size:
                raise ValueError(
                    "runtime compact vocab would shrink checkpoint tables: "
                    f"checkpoint={old_vocab_size}, runtime={target_vocab_size}"
                )
            if target_vocab_size > old_vocab_size:
                print(
                    "[*] Runtime compact vocab checkpoint expansion: "
                    f"{old_vocab_size} -> {target_vocab_size} rows"
                )
                print(f"    Source checkpoint modified on disk: NO ({path})")
                expansion = expand_compact_checkpoint_state_in_memory(
                    checkpoint,
                    old_vocab_size=old_vocab_size,
                    new_vocab_size=target_vocab_size,
                    state_dict_key="generator_state_dict",
                    vocab_table_keys=vocab_table_keys,
                    init=runtime_vocab_init,
                    copy_checkpoint=False,
                )
                print(
                    "    Expanded tables: "
                    + ", ".join(expansion.expanded_tables)
                )
                if expansion.skipped_leading_vocab_tensors:
                    print(
                        "    Other checkpoint tensors with old leading vocab size left for generic resize: "
                        + ", ".join(expansion.skipped_leading_vocab_tensors[:8])
                    )
            else:
                print(f"[*] Runtime compact vocab checkpoint expansion not needed: {target_vocab_size} rows")

        # Resize embedding/lm_head tensors if vocab size changed (e.g., new step tokens)
        for state_key in ("generator_state_dict",):
            if state_key not in checkpoint:
                continue
            sd = checkpoint[state_key]
            target_sd = self.generator.state_dict()
            for key, param in target_sd.items():
                if key in sd and sd[key].shape != param.shape:
                    old, new = sd[key], torch.zeros_like(param)
                    slices = tuple(slice(0, min(o, n)) for o, n in zip(old.shape, new.shape))
                    new[slices] = old[slices]
                    sd[key] = new
                    print(f"[*] Resized checkpoint '{state_key}.{key}': {old.shape} -> {new.shape}")

        # Load generator weights with strict=False to handle missing/extra keys gracefully
        gen_result = self.generator.load_state_dict(
            checkpoint["generator_state_dict"], strict=False
        )
        if gen_result.missing_keys or gen_result.unexpected_keys:
            print("[!] Generator checkpoint load issues:")
            if gen_result.missing_keys:
                print(f"    Missing keys ({len(gen_result.missing_keys)}): {gen_result.missing_keys[:5]}...")
            if gen_result.unexpected_keys:
                print(f"    Unexpected keys ({len(gen_result.unexpected_keys)}): {gen_result.unexpected_keys[:5]}...")
        else:
            print("[*] Generator weights loaded successfully (all keys matched)")

        if load_optimizer:
            checkpoint_optimizer_name = _infer_checkpoint_optimizer_name(checkpoint)
            runtime_name = (
                str(runtime_optimizer_name).lower()
                if runtime_optimizer_name is not None
                else None
            )
            if optimizer_resume_policy == "fresh":
                print(
                    "[!] Generator optimizer state explicitly discarded: "
                    f"checkpoint={checkpoint_optimizer_name or 'unknown'}, "
                    f"runtime={runtime_name or type(self.gen_optimizer).__name__}"
                )
            else:
                if (
                    checkpoint_optimizer_name is not None
                    and runtime_name is not None
                    and checkpoint_optimizer_name != runtime_name
                ):
                    raise RuntimeError(
                        "generator optimizer changed across strict resume: "
                        f"checkpoint={checkpoint_optimizer_name}, runtime={runtime_name}. "
                        "Use trainer.resume_optimizer_policy=fresh only when an "
                        "intentional optimizer reset is desired."
                    )
                try:
                    self.gen_optimizer.load_state_dict(
                        checkpoint["gen_optimizer_state_dict"]
                    )
                except (ValueError, KeyError, RuntimeError) as exc:
                    raise RuntimeError(
                        "failed to restore generator optimizer under strict resume"
                    ) from exc

        self.global_step = checkpoint.get("global_step", 0)

        if self.grad_scaler is not None and "grad_scaler_state_dict" in checkpoint:
            self.grad_scaler.load_state_dict(checkpoint["grad_scaler_state_dict"])

        # Return any extra state
        known_keys = {
            "generator_state_dict", "gen_optimizer_state_dict",
            "global_step", "config", "grad_scaler_state_dict",
        }
        extra_state = {k: v for k, v in checkpoint.items() if k not in known_keys}

        return extra_state


def _infer_checkpoint_optimizer_name(checkpoint: Dict[str, Any]) -> str | None:
    """Infer the serialized generator optimizer from config or slot names."""
    resolved = checkpoint.get("resolved_training_config")
    if isinstance(resolved, dict):
        trainer = resolved.get("trainer")
        if isinstance(trainer, dict):
            optimizer = trainer.get("optimizer")
            if isinstance(optimizer, dict) and optimizer.get("name"):
                return str(optimizer["name"]).lower()

    state_dict = checkpoint.get("gen_optimizer_state_dict")
    if not isinstance(state_dict, dict):
        return None
    states = state_dict.get("state")
    if not isinstance(states, dict):
        return None
    slot_names = {
        str(name)
        for state in states.values()
        if isinstance(state, dict)
        for name in state
    }
    if {"exp_avg", "exp_avg_sq"} <= slot_names:
        return "adamw"
    if {"m2", "nu"} <= slot_names:
        return "ademamix_b1zero"
    return None


def _infer_checkpoint_vocab_size(
    state_dict: Dict[str, torch.Tensor],
    vocab_table_keys: Sequence[str],
) -> int:
    """Infer compact vocab rows from declared checkpoint vocab tables."""

    sizes: dict[str, int] = {}
    for key in vocab_table_keys:
        tensor = state_dict.get(key)
        if not torch.is_tensor(tensor):
            raise KeyError(f"checkpoint is missing vocab table {key!r}")
        if tensor.ndim < 1:
            raise ValueError(f"checkpoint vocab table {key!r} must have at least one dimension")
        sizes[key] = int(tensor.shape[0])

    unique = sorted(set(sizes.values()))
    if len(unique) != 1:
        detail = ", ".join(f"{key}={size}" for key, size in sizes.items())
        raise ValueError(f"checkpoint vocab table row counts disagree: {detail}")
    return unique[0]
