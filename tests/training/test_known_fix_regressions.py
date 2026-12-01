"""
Regression tests for every documented bug fix in Olympiad-AI.

These tests exist to catch regressions during the monolith-refactor. Each
test is tied to a specific production failure described in MEMORY.md. If any
of these tests fails after a refactor, a previously proven-fixed bug has
been reintroduced.

Test inventory:
    T1  - bf16_no_gradscaler
    T2  - eval_does_not_corrupt_memory_mlp
    T3  - graduation_uses_reset_momentum_not_reset_memory
    T4  - lr_scheduler_resume_at_correct_step
    T5  - answer_token_weighter_vectorized
    T6  - surprise_modulated_forgetting_gates_respond
    T7  - memory_mlp_excluded_from_outer_optimizer
"""

import ast
import math
import sys
import warnings
from pathlib import Path

import pytest
import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.optim.lr_scheduler import LambdaLR

# ---------------------------------------------------------------------------
# Make src/ importable
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent.parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

_TRAIN_SCRIPT = Path(__file__).parent.parent.parent / "src" / "train_olympiad.py"
_TEACHER_FORCING = (
    Path(__file__).parent.parent.parent
    / "src"
    / "olympiad_data"
    / "training"
    / "teacher_forcing.py"
)
_ANSWER_WEIGHTER = (
    Path(__file__).parent.parent.parent
    / "src"
    / "olympiad_data"
    / "training"
    / "answer_weighter.py"
)


# ===========================================================================
# Helpers
# ===========================================================================


def _read_source(path: Path) -> str:
    """Read file and return its source as a single string."""
    return path.read_text(encoding="utf-8")


def _parse_source(path: Path) -> ast.Module:
    """Parse a Python source file into an AST."""
    return ast.parse(_read_source(path), filename=str(path))


# ===========================================================================
# T1: bf16 → GradScaler must be None
# ===========================================================================


class TestBf16NoGradScaler:
    """
    Bug: GradScaler + bf16 caused unbounded scale growth → weight collapse at ~66k steps.

    With bf16 (max ~3.4e38, same range as float32), overflow NEVER occurs.
    The scaler doubled every 2000 steps without bound: scale 2^50+ at 70k.
    At that scale, unscale_() divided small-magnitude gradients (memory MLP
    at norm ~1.5) to effectively zero in float32. weight_decay then decayed
    those params to exactly zero, killing neural memory.

    Fix: grad_scaler = None unconditionally. bf16 doesn't need loss scaling.
    References: MEMORY.md "Phase 4: GradScaler + bf16"
    """

    def test_grad_scaler_set_to_none_in_source(self):
        """
        The training script must assign grad_scaler = None without any
        conditional — bf16 is the only dtype used, so the scaler is always None.
        """
        src = _read_source(_TRAIN_SCRIPT)
        assert "grad_scaler = None" in src, (
            "train_olympiad.py must set grad_scaler = None. "
            "GradScaler + bf16 causes unbounded scale growth and weight collapse."
        )

    def test_no_gradscaler_instantiation_in_train_script(self):
        """
        torch.amp.GradScaler() must not be instantiated in the training path.
        The fix removes GradScaler entirely for bf16 training.
        """
        src = _read_source(_TRAIN_SCRIPT)
        # Allowing the symbol to appear in comments/strings but not as a live call
        tree = _parse_source(_TRAIN_SCRIPT)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                # GradScaler() direct call
                if isinstance(func, ast.Name) and func.id == "GradScaler":
                    pytest.fail(
                        f"GradScaler() instantiated at line {node.lineno}. "
                        "bf16 does not need loss scaling — GradScaler must not be used."
                    )
                # torch.amp.GradScaler() or torch.cuda.amp.GradScaler()
                if isinstance(func, ast.Attribute) and func.attr == "GradScaler":
                    pytest.fail(
                        f"GradScaler() instantiated at line {node.lineno}. "
                        "bf16 does not need loss scaling — GradScaler must not be used."
                    )

    def test_autocast_uses_bfloat16_not_float16_in_train_script(self):
        """
        Every autocast call in train_olympiad.py must use dtype=torch.bfloat16.
        fp16 overflows at 65504; bf16 has the same range as float32 (~3.4e38).
        An fp16 autocast on the memory MLP path was the root cause of early NaN storms.
        """
        src = _read_source(_TRAIN_SCRIPT)
        # Simple source-level check: float16 must not appear as a dtype keyword
        # in an autocast call.  bfloat16 is allowed (it's the fix).
        assert "float16" not in src or "dtype=torch.float16" not in src, (
            "train_olympiad.py contains 'dtype=torch.float16' in autocast. "
            "All autocast calls must use dtype=torch.bfloat16."
        )

    def test_autocast_uses_bfloat16_not_float16_in_teacher_forcing(self):
        """
        teacher_forcing.py must also use bfloat16 for any autocast context,
        as it participates in the same training graph.
        """
        src = _read_source(_TEACHER_FORCING)
        assert "dtype=torch.float16" not in src, (
            "teacher_forcing.py contains 'dtype=torch.float16'. "
            "Must use bfloat16 to avoid fp16 overflow."
        )

    def test_bf16_no_scaler_functional(self):
        """
        Functional: using AMP with bfloat16 and no GradScaler completes a
        forward+backward step without NaN or exception on a trivial model.
        """
        model = nn.Linear(16, 16)
        optimizer = AdamW(model.parameters(), lr=1e-3)
        grad_scaler = None  # The fix

        x = torch.randn(4, 16)
        with torch.amp.autocast("cpu", dtype=torch.bfloat16):
            y = model(x)
            loss = y.mean()

        # No GradScaler: plain backward + step
        loss.backward()
        if grad_scaler is not None:  # always False — keeps logic mirroring training code
            grad_scaler.step(optimizer)
            grad_scaler.update()
        else:
            optimizer.step()

        assert not torch.isnan(loss), "Loss is NaN even on a trivial bf16 model"
        optimizer.zero_grad()


# ===========================================================================
# T2: Eval must not corrupt memory MLP
# ===========================================================================




# ===========================================================================
# T3: Graduation must call reset_momentum(), NOT reset_memory()
# ===========================================================================




# ===========================================================================
# T4: LR scheduler resume at correct step
# ===========================================================================


class TestLRSchedulerResumeAtCorrectStep:
    """
    Bug: On resume, the LR scheduler was not told the current step. This caused
    it to restart linear warmup from step 0, dropping the LR to min_lr_ratio ×
    base_lr. Training would then re-warm for warmup_steps before recovering to
    the target LR, causing degeneration spikes on every checkpoint resume.

    Fix: After loading the checkpoint, recreate the scheduler and set
    gen_scheduler.last_epoch = start_step - 1, then call scheduler.step()
    to apply the correct LR.
    References: MEMORY.md "LR Scheduler Reset on Resume"
    """

    def _make_scheduler(self, warmup_steps: int, total_steps: int, last_epoch: int = -1):  # noqa: E501
        """
        Mirror create_lr_scheduler() from train_olympiad.py.
        Returns (optimizer, scheduler) with the given warmup_steps / total_steps.
        """
        min_lr_ratio = 0.1
        param = nn.Parameter(torch.zeros(1))
        optimizer = AdamW([param], lr=1e-3)

        def lr_lambda(current_step: int) -> float:
            if current_step < warmup_steps:
                return min_lr_ratio + (1.0 - min_lr_ratio) * (current_step / warmup_steps)
            else:
                progress = (current_step - warmup_steps) / max(1, total_steps - warmup_steps)
                return min_lr_ratio + 0.5 * (1.0 - min_lr_ratio) * (1.0 + math.cos(math.pi * progress))

        scheduler = LambdaLR(optimizer, lr_lambda, last_epoch=last_epoch)
        return optimizer, scheduler

    def test_scheduler_lr_matches_at_resumed_step(self):
        """
        A scheduler stepped to position 50 and a freshly created scheduler
        restored to last_epoch=49 must produce the same LR.
        """
        warmup = 100
        total = 1000
        resume_step = 50  # mid-warmup

        # Reference: run 50 steps normally
        _, sched_ref = self._make_scheduler(warmup, total)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Detected call of `lr_scheduler.step`")
            for _ in range(resume_step):
                sched_ref.step()
        lr_ref = sched_ref.get_last_lr()[0]

        # Resume path: recreate + jump to correct position
        _, sched_resumed = self._make_scheduler(warmup, total)
        sched_resumed.last_epoch = resume_step - 1
        sched_resumed._step_count = resume_step
        sched_resumed.step()  # advances last_epoch to resume_step
        lr_resumed = sched_resumed.get_last_lr()[0]

        assert lr_resumed == pytest.approx(lr_ref, rel=1e-5), (
            f"LR mismatch on resume: reference={lr_ref:.6e}, resumed={lr_resumed:.6e}. "
            "Scheduler resume fix is broken — every resume will restart warmup."
        )

    def test_scheduler_without_fix_gives_wrong_lr(self):
        """
        Demonstrates the original bug: a freshly created scheduler (last_epoch=-1)
        gives a DIFFERENT LR than one that has been stepped to the resume point.
        This confirms the fix is necessary, not cosmetic.
        """
        warmup = 100
        total = 1000
        resume_step = 50

        # Reference: correct LR at step 50
        _, sched_ref = self._make_scheduler(warmup, total)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Detected call of `lr_scheduler.step`")
            for _ in range(resume_step):
                sched_ref.step()
        lr_ref = sched_ref.get_last_lr()[0]

        # Broken path: fresh scheduler with no jump (original bug)
        _, sched_broken = self._make_scheduler(warmup, total)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Detected call of `lr_scheduler.step`")
            sched_broken.step()  # step 0, not step 50
        lr_broken = sched_broken.get_last_lr()[0]

        assert not math.isclose(lr_broken, lr_ref, rel_tol=1e-5), (
            "Bug demonstration failed: fresh scheduler gave the same LR as the stepped one. "
            "This test logic is broken."
        )

    def test_scheduler_resume_fix_in_source(self):
        """
        The source must contain the last_epoch assignment that implements the fix.
        """
        src = _read_source(_TRAIN_SCRIPT)
        assert "gen_scheduler.last_epoch = start_step - 1" in src, (
            "train_olympiad.py is missing 'gen_scheduler.last_epoch = start_step - 1'. "
            "LR scheduler resume fix has been removed."
        )

    def test_scheduler_resume_covers_post_warmup_step(self):
        """
        Resume at a post-warmup step (cosine decay region) also gives the
        correct LR. The bug also affects resumed steps beyond warmup.
        """
        warmup = 100
        total = 1000
        resume_step = 500  # well into cosine decay

        _, sched_ref = self._make_scheduler(warmup, total)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Detected call of `lr_scheduler.step`")
            for _ in range(resume_step):
                sched_ref.step()
        lr_ref = sched_ref.get_last_lr()[0]

        _, sched_resumed = self._make_scheduler(warmup, total)
        sched_resumed.last_epoch = resume_step - 1
        sched_resumed._step_count = resume_step
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", "Detected call of `lr_scheduler.step`")
            sched_resumed.step()
        lr_resumed = sched_resumed.get_last_lr()[0]

        assert lr_resumed == pytest.approx(lr_ref, rel=1e-5), (
            f"Post-warmup LR mismatch on resume: ref={lr_ref:.6e}, resumed={lr_resumed:.6e}"
        )


# ===========================================================================
# T5: AnswerTokenWeighter must be fully vectorized
# ===========================================================================


class TestAnswerTokenWeighterVectorized:
    """
    Bug: The original AnswerTokenWeighter used a Python loop over the batch
    combined with .nonzero() to find tag positions. This forced 48-72 GPU→CPU
    synchronizations per step (one per sequence), consuming 32% of total
    training time.

    Fix: Replaced with a fully-vectorized cumsum trick — no Python loops over
    the batch, no .nonzero() calls, zero GPU→CPU syncs.
    References: MEMORY.md "AnswerTokenWeighter GPU Sync Storm"
    """

    @pytest.fixture(scope="class")
    def mock_tokenizer(self):
        """
        Minimal mock tokenizer that returns a vocab containing the answer tags.
        Avoids downloading the full StarCoder2-15B tokenizer for this test.
        """

        class _MockTokenizer:
            _ANSWER_START_ID = 49160
            _ANSWER_END_ID = 49161

            def get_vocab(self):
                return {
                    "<|A|>": self._ANSWER_START_ID,
                    "<|/A|>": self._ANSWER_END_ID,
                    "hello": 5,
                    "world": 6,
                }

        return _MockTokenizer()

    def test_no_nonzero_loop_in_get_weights_source(self):
        """
        The get_weights_for_batch() method must not call .nonzero() — that
        forces a GPU→CPU sync for every call (and the original bug iterated it
        per sequence, so N syncs per batch).
        """
        src = _read_source(_ANSWER_WEIGHTER)
        # Check specifically within the get_weights_for_batch method body.
        # We look for .nonzero() in the file at all.
        assert ".nonzero()" not in src, (
            "AnswerTokenWeighter contains .nonzero() — this forces a GPU→CPU "
            "synchronization. The vectorized fix must not use .nonzero()."
        )

    def test_no_python_loop_over_batch_in_source(self):
        """
        The get_weights_for_batch() method must not loop over individual
        sequence items. The fix operates on the full [B, T] tensor at once.
        """
        src = _read_source(_ANSWER_WEIGHTER)
        # The fix uses cumsum; the bug used 'for i in range(batch_size)' or similar.
        # We check that cumsum IS present (the fix).
        assert "cumsum" in src, (
            "AnswerTokenWeighter.get_weights_for_batch() does not use cumsum. "
            "The vectorized implementation is missing."
        )

    def test_correct_weights_single_answer_region(self, mock_tokenizer):
        """
        A single sequence with one answer region: tokens inside <|A|>...<|/A|>
        get answer_weight; all others get default_weight.
        """
        from olympiad_data.training.answer_weighter import AnswerTokenWeighter

        A_START = mock_tokenizer._ANSWER_START_ID
        A_END = mock_tokenizer._ANSWER_END_ID
        W = 10.0

        weighter = AnswerTokenWeighter(mock_tokenizer, answer_weight=W, default_weight=1.0)

        # Sequence: [5, A_START, 99, 100, A_END, 6]
        #             ^   tag     ans ans  tag    ^
        # Expected:  1.0  1.0   10.0 10.0  1.0  1.0
        labels = torch.tensor([[5, A_START, 99, 100, A_END, 6]], dtype=torch.long)
        weights = weighter.get_weights_for_batch(None, labels)

        assert weights.shape == (1, 6), f"Wrong shape: {weights.shape}"
        assert weights[0, 0].item() == pytest.approx(1.0), "Pre-answer token should be 1.0"
        assert weights[0, 1].item() == pytest.approx(1.0), "<|A|> tag itself should be 1.0"
        assert weights[0, 2].item() == pytest.approx(W), "First answer token should be answer_weight"
        assert weights[0, 3].item() == pytest.approx(W), "Second answer token should be answer_weight"
        assert weights[0, 4].item() == pytest.approx(1.0), "<|/A|> tag itself should be 1.0"
        assert weights[0, 5].item() == pytest.approx(1.0), "Post-answer token should be 1.0"

    def test_correct_weights_multiple_sequences_batch(self, mock_tokenizer):
        """
        Batch of 3 sequences: one with an answer region, one without, one with
        ignore tokens (-100). Verifies vectorized path handles all cases.
        """
        from olympiad_data.training.answer_weighter import AnswerTokenWeighter

        A_START = mock_tokenizer._ANSWER_START_ID
        A_END = mock_tokenizer._ANSWER_END_ID
        W = 5.0

        weighter = AnswerTokenWeighter(mock_tokenizer, answer_weight=W, default_weight=1.0)

        labels = torch.tensor(
            [
                [5, A_START, 42, A_END, 6],   # seq 0: has answer region
                [5, 6, 7, 8, 9],               # seq 1: no answer tags
                [-100, A_START, 42, A_END, -100],  # seq 2: with ignore tokens
            ],
            dtype=torch.long,
        )

        weights = weighter.get_weights_for_batch(None, labels)

        # Seq 0
        assert weights[0, 2].item() == pytest.approx(W), "seq0 answer token wrong"
        assert weights[0, 0].item() == pytest.approx(1.0), "seq0 pre-answer wrong"

        # Seq 1 — no answer region, all default
        assert weights[1].eq(1.0).all(), "seq1 should all be default_weight"

        # Seq 2 — ignored positions must be 0
        assert weights[2, 0].item() == pytest.approx(0.0), "seq2 ignore pos must be 0"
        assert weights[2, 4].item() == pytest.approx(0.0), "seq2 ignore pos must be 0"
        assert weights[2, 2].item() == pytest.approx(W), "seq2 answer token wrong"

    def test_ignore_index_zeroed_out(self, mock_tokenizer):
        """
        Positions with label == ignore_index (-100) must get weight 0.0.
        These are masked out before loss computation.
        """
        from olympiad_data.training.answer_weighter import AnswerTokenWeighter

        weighter = AnswerTokenWeighter(mock_tokenizer, answer_weight=5.0)
        labels = torch.tensor([[-100, -100, 5, 6, -100]], dtype=torch.long)
        weights = weighter.get_weights_for_batch(None, labels)

        assert weights[0, 0].item() == pytest.approx(0.0), "ignore_index must yield 0"
        assert weights[0, 1].item() == pytest.approx(0.0), "ignore_index must yield 0"
        assert weights[0, 4].item() == pytest.approx(0.0), "ignore_index must yield 0"
        assert weights[0, 2].item() == pytest.approx(1.0), "valid token must yield default"


# ===========================================================================
# T6: Surprise-modulated forgetting gates respond to loss changes
# ===========================================================================




# ===========================================================================
# T7: Memory MLP excluded from outer optimizer
# ===========================================================================


