"""
tests/training/shared/test_scheduler.py
========================================

Behavioral baseline tests for the LR scheduler created by
``create_lr_scheduler`` in train_olympiad.py.

These tests lock in the EXISTING behavior of the scheduler so that any
refactoring of the training loop can be validated against them.

Scheduler contract:
  - Linear warmup from min_lr_ratio to 1.0 (relative to base_lr) over
    ``warmup_steps`` steps.
  - Cosine decay from 1.0 back down to min_lr_ratio over the remaining
    ``total_steps - warmup_steps`` steps.
  - LR never drops below ``min_lr_ratio * base_lr``.

Resume contract (critical bug fix, see MEMORY.md):
  - Re-creating the scheduler and setting ``.last_epoch = start_step - 1``
    and ``._step_count = start_step`` then calling ``.step()`` produces the
    same LR as the original scheduler had at that step.
"""

import math
import sys
from pathlib import Path

import pytest
import torch
from torch.optim.lr_scheduler import LambdaLR

# ---------------------------------------------------------------------------
# Make src/ importable when running pytest from the repo root
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent.parent.parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from train_olympiad import create_lr_scheduler  # noqa: E402


# ===========================================================================
# Helpers
# ===========================================================================

BASE_LR = 1e-4


def _fresh_optimizer() -> torch.optim.Optimizer:
    """Return a minimal Adam optimizer with a single dummy parameter."""
    param = torch.zeros(1, requires_grad=True)
    return torch.optim.Adam([param], lr=BASE_LR)


def _lr_at_step(
    target_step: int,
    warmup_steps: int = 100,
    total_steps: int = 1000,
    min_lr_ratio: float = 0.1,
) -> float:
    """
    Run the scheduler from step 0 to ``target_step`` and return the
    resulting LR.

    We follow the canonical PyTorch ordering: optimizer.step() first, then
    scheduler.step().  The initial LR (before any step) is queried by
    reading get_last_lr() once the scheduler has been constructed.
    """
    param = torch.zeros(1, requires_grad=True)
    opt = torch.optim.Adam([param], lr=BASE_LR)
    sched = create_lr_scheduler(
        opt,
        warmup_steps=warmup_steps,
        total_steps=total_steps,
        min_lr_ratio=min_lr_ratio,
    )
    for _ in range(target_step):
        opt.zero_grad()
        (param ** 2).backward()
        opt.step()
        sched.step()
    return sched.get_last_lr()[0]


# ===========================================================================
# Tests
# ===========================================================================


class TestSchedulerWarmup:
    """Verify linear warmup phase ramps LR correctly."""

    def test_warmup_ramps_lr(self):
        """
        Verify that LR increases monotonically from min_lr_ratio to 1.0
        (relative to base_lr) over the warmup period.

        At step 0 the LR multiplier should be min_lr_ratio (0.1), reaching
        exactly base_lr (multiplier 1.0) at step 100.
        """
        warmup_steps = 100
        min_lr_ratio = 0.1
        expected_start = BASE_LR * min_lr_ratio  # 1e-5
        expected_end = BASE_LR                   # 1e-4

        lr_start = _lr_at_step(0, warmup_steps=warmup_steps, min_lr_ratio=min_lr_ratio)
        lr_mid = _lr_at_step(50, warmup_steps=warmup_steps, min_lr_ratio=min_lr_ratio)
        lr_end = _lr_at_step(100, warmup_steps=warmup_steps, min_lr_ratio=min_lr_ratio)

        assert abs(lr_start - expected_start) < 1e-9, (
            f"LR at step 0 should be min_lr_ratio*base_lr={expected_start:.2e}, got {lr_start:.2e}"
        )
        assert abs(lr_end - expected_end) < 1e-9, (
            f"LR at warmup end (step {warmup_steps}) should be base_lr={expected_end:.2e}, "
            f"got {lr_end:.2e}"
        )
        # Midpoint should be approximately halfway between start and end
        expected_mid = expected_start + 0.5 * (expected_end - expected_start)
        assert abs(lr_mid - expected_mid) < 1e-9, (
            f"LR at step 50 should be {expected_mid:.2e}, got {lr_mid:.2e}"
        )

    def test_warmup_is_monotonically_increasing(self):
        """LR must increase or stay flat at every step during warmup (never dips)."""
        warmup_steps = 100
        lrs = [_lr_at_step(s, warmup_steps=warmup_steps) for s in range(0, 101, 10)]
        for prev, curr in zip(lrs, lrs[1:]):
            assert curr >= prev - 1e-12, (
                f"LR decreased during warmup: {prev:.6e} -> {curr:.6e}"
            )

    def test_initial_lr_is_min_lr_ratio(self):
        """
        LR at step 0 equals min_lr_ratio * base_lr regardless of warmup length.

        This is the 'starts from' point, not zero.
        """
        for min_lr_ratio in [0.01, 0.1, 0.3]:
            lr = _lr_at_step(0, warmup_steps=200, min_lr_ratio=min_lr_ratio)
            expected = BASE_LR * min_lr_ratio
            assert abs(lr - expected) < 1e-10, (
                f"min_lr_ratio={min_lr_ratio}: expected {expected:.2e}, got {lr:.2e}"
            )


class TestSchedulerCosineDecay:
    """Verify cosine decay phase after warmup."""

    def test_cosine_decay(self):
        """
        After warmup the LR should follow a cosine curve from base_lr down
        to min_lr_ratio * base_lr.

        We sample a few interior steps and verify they match the expected
        cosine formula directly.
        """
        warmup_steps = 100
        total_steps = 1000
        min_lr_ratio = 0.1

        def expected_lr(step: int) -> float:
            """Reference implementation of the cosine decay formula."""
            if step < warmup_steps:
                return BASE_LR * (min_lr_ratio + (1.0 - min_lr_ratio) * step / warmup_steps)
            progress = (step - warmup_steps) / max(1, total_steps - warmup_steps)
            return BASE_LR * (min_lr_ratio + 0.5 * (1.0 - min_lr_ratio) * (1.0 + math.cos(math.pi * progress)))

        for step in [100, 200, 500, 800, 999]:
            actual = _lr_at_step(step, warmup_steps=warmup_steps, total_steps=total_steps, min_lr_ratio=min_lr_ratio)
            expected = expected_lr(step)
            assert abs(actual - expected) < 1e-9, (
                f"Step {step}: expected {expected:.8e}, got {actual:.8e}"
            )

    def test_cosine_is_monotonically_decreasing_after_warmup(self):
        """LR must decrease or stay flat at every step after warmup ends."""
        warmup_steps = 100
        total_steps = 1000
        # Sample steps in the decay region only
        sample_steps = list(range(100, 1001, 100))
        lrs = [_lr_at_step(s, warmup_steps=warmup_steps, total_steps=total_steps) for s in sample_steps]
        for prev, curr in zip(lrs, lrs[1:]):
            assert curr <= prev + 1e-12, (
                f"LR increased during cosine decay: {prev:.6e} -> {curr:.6e}"
            )


class TestSchedulerMinLR:
    """Verify the minimum LR floor is respected."""

    def test_min_lr_ratio_floor(self):
        """
        LR at total_steps should equal exactly min_lr_ratio * base_lr.

        This is the guaranteed floor — the scheduler never produces a lower LR.
        """
        warmup_steps = 100
        total_steps = 1000
        min_lr_ratio = 0.1
        expected_floor = BASE_LR * min_lr_ratio

        lr_at_end = _lr_at_step(total_steps, warmup_steps=warmup_steps, total_steps=total_steps, min_lr_ratio=min_lr_ratio)
        assert abs(lr_at_end - expected_floor) < 1e-10, (
            f"LR at total_steps should be the min floor {expected_floor:.2e}, got {lr_at_end:.2e}"
        )

    @pytest.mark.parametrize("min_lr_ratio", [0.01, 0.05, 0.1, 0.2])
    def test_lr_never_drops_below_min_ratio(self, min_lr_ratio: float):
        """
        Across the full schedule, no step produces an LR below min_lr_ratio * base_lr.
        """
        warmup_steps = 50
        total_steps = 500
        floor = BASE_LR * min_lr_ratio
        # Sample 20 evenly spaced steps across the full schedule
        for step in range(0, total_steps + 1, total_steps // 20):
            lr = _lr_at_step(
                step,
                warmup_steps=warmup_steps,
                total_steps=total_steps,
                min_lr_ratio=min_lr_ratio,
            )
            assert lr >= floor - 1e-10, (
                f"LR={lr:.4e} dropped below floor={floor:.4e} at step={step}, "
                f"min_lr_ratio={min_lr_ratio}"
            )


class TestSchedulerResume:
    """
    Tests for the resume bug fix.

    The fix (in train_olympiad.py ~line 2876-2888):
      1. Re-create the scheduler fresh with create_lr_scheduler().
      2. Set scheduler.last_epoch = start_step - 1
      3. Set scheduler._step_count = start_step
      4. Call scheduler.step() once to apply the resumed LR.

    After step 4, get_last_lr() should match the LR that the original
    scheduler had at that same step.
    """

    def test_resume_at_correct_step(self):
        """
        Simulate a resume at step 50: recreate the scheduler and apply the
        fix, then verify the resulting LR matches what the original scheduler
        had at step 50.
        """
        warmup_steps = 100
        total_steps = 1000
        resume_step = 50

        # Original: run from step 0 to step 50
        lr_original = _lr_at_step(resume_step, warmup_steps=warmup_steps, total_steps=total_steps)

        # Resumed: fresh scheduler + fix from train_olympiad.py
        param = torch.zeros(1, requires_grad=True)
        opt = torch.optim.Adam([param], lr=BASE_LR)
        sched = create_lr_scheduler(opt, warmup_steps=warmup_steps, total_steps=total_steps)
        sched.last_epoch = resume_step - 1
        sched._step_count = resume_step
        sched.step()
        lr_resumed = sched.get_last_lr()[0]

        assert abs(lr_original - lr_resumed) < 1e-10, (
            f"After resume fix at step {resume_step}: "
            f"original LR={lr_original:.8e}, resumed LR={lr_resumed:.8e}"
        )

    @pytest.mark.parametrize("resume_step", [1, 50, 100, 500, 999])
    def test_resume_at_various_steps(self, resume_step: int):
        """
        Resume fix should work across all phases: warmup, cosine decay,
        and at the very end of the schedule.
        """
        warmup_steps = 100
        total_steps = 1000

        lr_original = _lr_at_step(resume_step, warmup_steps=warmup_steps, total_steps=total_steps)

        param = torch.zeros(1, requires_grad=True)
        opt = torch.optim.Adam([param], lr=BASE_LR)
        sched = create_lr_scheduler(opt, warmup_steps=warmup_steps, total_steps=total_steps)
        sched.last_epoch = resume_step - 1
        sched._step_count = resume_step
        sched.step()
        lr_resumed = sched.get_last_lr()[0]

        assert abs(lr_original - lr_resumed) < 1e-10, (
            f"Resume mismatch at step {resume_step}: "
            f"original={lr_original:.8e}, resumed={lr_resumed:.8e}"
        )

    def test_bad_resume_without_fix_restarts_warmup(self):
        """
        Demonstrate the original bug: recreating the scheduler WITHOUT the
        fix causes warmup to restart from step 0, resulting in a very low LR.

        This test verifies that the fix is actually needed — without it,
        the LR would be wrong.
        """
        warmup_steps = 100
        total_steps = 1000
        resume_step = 500  # Deep in cosine decay

        lr_original = _lr_at_step(resume_step, warmup_steps=warmup_steps, total_steps=total_steps)

        # Naively recreated scheduler (bug path): LR will be at step 0 value
        param = torch.zeros(1, requires_grad=True)
        opt = torch.optim.Adam([param], lr=BASE_LR)
        sched = create_lr_scheduler(opt, warmup_steps=warmup_steps, total_steps=total_steps)
        # NO fix applied — just call step() once as the loop would
        sched.step()
        lr_naive = sched.get_last_lr()[0]

        # The naive LR should be near the warmup start, NOT the mid-cosine value
        assert lr_naive < lr_original * 0.5, (
            f"Expected naive restart to produce a much lower LR than {lr_original:.4e}, "
            f"but got {lr_naive:.4e} (the fix may not be necessary, or the test logic is wrong)"
        )


class TestSchedulerStateRoundtrip:
    """Verify scheduler state can be saved and restored via state_dict."""

    def test_scheduler_state_roundtrip(self):
        """
        Save scheduler state_dict, load into a fresh scheduler, verify LR matches.

        This is the standard PyTorch checkpoint/resume mechanism.
        """
        warmup_steps = 100
        total_steps = 1000
        run_steps = 75

        # Run original scheduler to step 75
        param1 = torch.zeros(1, requires_grad=True)
        opt1 = torch.optim.Adam([param1], lr=BASE_LR)
        sched1 = create_lr_scheduler(opt1, warmup_steps=warmup_steps, total_steps=total_steps)
        for _ in range(run_steps):
            opt1.zero_grad()
            (param1 ** 2).backward()
            opt1.step()
            sched1.step()
        lr_before_save = sched1.get_last_lr()[0]
        state = sched1.state_dict()

        # Restore into a fresh scheduler
        param2 = torch.zeros(1, requires_grad=True)
        opt2 = torch.optim.Adam([param2], lr=BASE_LR)
        sched2 = create_lr_scheduler(opt2, warmup_steps=warmup_steps, total_steps=total_steps)
        sched2.load_state_dict(state)
        lr_after_restore = sched2.get_last_lr()[0]

        assert abs(lr_before_save - lr_after_restore) < 1e-12, (
            f"LR mismatch after state_dict roundtrip: "
            f"before={lr_before_save:.8e}, after={lr_after_restore:.8e}"
        )

    def test_scheduler_continues_correctly_after_restore(self):
        """
        After restoring state_dict, the scheduler should continue stepping
        as if it had never been interrupted.
        """
        warmup_steps = 50
        total_steps = 500
        split_step = 100

        # Reference: uninterrupted run to split_step + 10 more steps
        param_ref = torch.zeros(1, requires_grad=True)
        opt_ref = torch.optim.Adam([param_ref], lr=BASE_LR)
        sched_ref = create_lr_scheduler(opt_ref, warmup_steps=warmup_steps, total_steps=total_steps)
        for _ in range(split_step + 10):
            opt_ref.zero_grad()
            (param_ref ** 2).backward()
            opt_ref.step()
            sched_ref.step()
        lr_ref = sched_ref.get_last_lr()[0]

        # Interrupted: run to split_step, save, restore, then 10 more
        param_int = torch.zeros(1, requires_grad=True)
        opt_int = torch.optim.Adam([param_int], lr=BASE_LR)
        sched_int = create_lr_scheduler(opt_int, warmup_steps=warmup_steps, total_steps=total_steps)
        for _ in range(split_step):
            opt_int.zero_grad()
            (param_int ** 2).backward()
            opt_int.step()
            sched_int.step()
        state = sched_int.state_dict()

        param_res = torch.zeros(1, requires_grad=True)
        opt_res = torch.optim.Adam([param_res], lr=BASE_LR)
        sched_res = create_lr_scheduler(opt_res, warmup_steps=warmup_steps, total_steps=total_steps)
        sched_res.load_state_dict(state)
        for _ in range(10):
            opt_res.zero_grad()
            (param_res ** 2).backward()
            opt_res.step()
            sched_res.step()
        lr_res = sched_res.get_last_lr()[0]

        assert abs(lr_ref - lr_res) < 1e-12, (
            f"LR after restore+continue differs from uninterrupted: "
            f"ref={lr_ref:.8e}, restored={lr_res:.8e}"
        )
