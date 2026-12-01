"""RMSNorm.

Moved here by the Spec 01 cleanup (step 0) from the Titans package, which the
same spec deletes. Class body is unchanged, so state-dict keys are unchanged:
`nn.Module` names parameters by attribute, not by module path. Verified by
loading checkpoint-blueberry-stage-2/final_step_261201.pt with strict=True
(243 tensors, no missing or unexpected keys).
"""

import torch
import torch.nn as nn


class RMSNorm(nn.Module):
    """
    Root Mean Square Normalization.

    More stable than LayerNorm for transformer architectures as it doesn't
    depend on batch statistics (no mean centering).

    Formula:
        x_norm = x / RMS(x) * scale
        where RMS(x) = sqrt(mean(x²) + eps)

    Args:
        dim: Embedding dimension
        eps: Epsilon for numerical stability (default: 1e-5)
        use_adaptive_eps: If True, scale epsilon with input variance (default: False)
        clamp_scale: If True, clamp learnable scale to [0.1, 10.0] to prevent explosion (default: True)
        nan_check_interval: Check for NaN/Inf every N forward calls (0=disabled, default=0)

    Shape:
        Input: [..., dim]
        Output: [..., dim]

    Example:
        >>> norm = RMSNorm(640)
        >>> x = torch.randn(2, 512, 640)
        >>> x_norm = norm(x)
        >>> x_norm.shape
        torch.Size([2, 512, 640])
    """

    def __init__(self, dim: int, eps: float = 1e-5, use_adaptive_eps: bool = False,
                 clamp_scale: bool = True, nan_check_interval: int = 0):
        super().__init__()
        self.eps = eps
        self.use_adaptive_eps = use_adaptive_eps
        self.clamp_scale = clamp_scale
        self.nan_check_interval = nan_check_interval
        self._forward_count = 0
        self.scale = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Apply RMS normalization with optional adaptive epsilon and scale clamping.

        Args:
            x: Input tensor [..., dim]

        Returns:
            Normalized tensor [..., dim]
        """
        # Compute variance: mean(x²)
        variance = x.pow(2).mean(dim=-1, keepdim=True)

        # Choose epsilon strategy
        if self.use_adaptive_eps:
            eps_adaptive = torch.clamp(variance * 1e-6, min=1e-8, max=1e-4)
        else:
            eps_adaptive = self.eps

        # Compute RMS: sqrt(variance + eps)
        rms = torch.sqrt(variance + eps_adaptive)

        # Apply learnable scale with optional clamping
        if self.clamp_scale:
            scale_clamped = torch.clamp(self.scale, min=0.1, max=10.0)
        else:
            scale_clamped = self.scale

        # Normalize and scale
        x_norm = x / rms * scale_clamped.to(x.dtype)

        # NaN/Inf safety: periodic check only (avoids GPU sync every forward)
        # The per-call check was causing 178 GPU->CPU synchronizations per step
        if self.nan_check_interval > 0:
            self._forward_count += 1
            if self._forward_count % self.nan_check_interval == 0:
                if torch.isnan(x_norm).any() or torch.isinf(x_norm).any():
                    import warnings
                    warnings.warn(
                        f"RMSNorm produced NaN/Inf at call {self._forward_count} "
                        f"- returning scaled input"
                    )
                    return x * scale_clamped.to(x.dtype)

        return x_norm
