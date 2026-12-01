"""The trainer's ``[VRAM]`` log lines around eval and debug generation.

``torch.cuda.reset_peak_memory_stats`` and ``torch.cuda.memory_allocated``
raise on a machine without CUDA, and the eval block called them
unconditionally, so eval and debug generation crashed on a CPU device. Off
CUDA every method here writes nothing and touches no ``torch.cuda`` call: a
CPU run has no allocator statistics to report.
"""
from __future__ import annotations

from typing import Any, Callable, Optional

import torch

__all__ = ["VramProbe"]

_MB = 1024 ** 2


class VramProbe:
    """Allocated and peak CUDA memory across one block, as log lines.

    ``start`` resets the peak counter and logs the allocated memory;
    ``finish`` logs allocated, peak and delta, empties the cache and logs
    the allocated memory after that. Both are no-ops off CUDA.
    """

    def __init__(self, device: Any) -> None:
        self.device = torch.device(device)
        self.enabled = self.device.type == "cuda"
        self._before: Optional[float] = None

    def start(self, write: Callable[[str], Any], label: str) -> None:
        if not self.enabled:
            return
        torch.cuda.reset_peak_memory_stats(self.device)
        self._before = torch.cuda.memory_allocated(self.device) / _MB
        write(f"[VRAM] Before {label}: {self._before:.0f} MB allocated")

    def finish(self, write: Callable[[str], Any], label: str) -> None:
        if not self.enabled:
            return
        if self._before is None:
            raise RuntimeError(f"VramProbe.finish({label!r}) without a matching start()")
        after = torch.cuda.memory_allocated(self.device) / _MB
        peak = torch.cuda.max_memory_allocated(self.device) / _MB
        write(f"[VRAM] After {label}: {after:.0f} MB allocated, peak: {peak:.0f} MB, delta: {after - self._before:+.0f} MB")
        torch.cuda.empty_cache()
        cleared = torch.cuda.memory_allocated(self.device) / _MB
        write(f"[VRAM] After empty_cache: {cleared:.0f} MB")
        self._before = None
