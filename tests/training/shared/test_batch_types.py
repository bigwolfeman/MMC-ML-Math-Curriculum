"""
tests/training/shared/test_batch_types.py
==========================================

Behavioral baseline tests for the ``TrainingBatch`` dataclass defined in
``src/olympiad_data/training/teacher_forcing.py``.

TrainingBatch is the core data-transfer object between the data pipeline and
the training step functions.  It is a plain ``@dataclass`` with three fields:

    input_ids       : torch.Tensor [B, T]
    target_ids      : torch.Tensor [B, T]
    attention_mask  : Optional[torch.Tensor]  (default None)

And two computed properties:

    batch_size  : int  — B (inferred from input_ids.shape[0])
    seq_len     : int  — T (inferred from input_ids.shape[1])

There is NO ``.to()`` method on the dataclass itself; moving to device must
be done field-by-field.
"""

import sys
from pathlib import Path
from typing import Optional

import pytest
import torch

# ---------------------------------------------------------------------------
# Make src/ importable when running pytest from the repo root
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent.parent.parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from olympiad_data.training.teacher_forcing import TrainingBatch  # noqa: E402


# ===========================================================================
# Helpers
# ===========================================================================


def _make_batch(
    batch_size: int = 4,
    seq_len: int = 32,
    vocab_size: int = 1024,
    device: str = "cpu",
    include_mask: bool = True,
    seed: int = 42,
) -> TrainingBatch:
    """
    Create a deterministic TrainingBatch on the specified device.

    Args:
        batch_size:    B dimension.
        seq_len:       T dimension.
        vocab_size:    Upper bound for random token ids (exclusive).
        device:        Target torch device string.
        include_mask:  If True, create an all-ones attention_mask.
        seed:          RNG seed for reproducibility.
    """
    rng = torch.Generator(device="cpu")
    rng.manual_seed(seed)
    input_ids = torch.randint(0, vocab_size, (batch_size, seq_len), generator=rng).to(device)
    target_ids = torch.randint(0, vocab_size, (batch_size, seq_len), generator=rng).to(device)
    mask = torch.ones(batch_size, seq_len, dtype=torch.long, device=device) if include_mask else None
    return TrainingBatch(input_ids=input_ids, target_ids=target_ids, attention_mask=mask)


# ===========================================================================
# Tests: creation and field access
# ===========================================================================


class TestTrainingBatchCreation:
    """Verify basic construction and field access."""

    def test_creation_with_all_fields(self):
        """
        TrainingBatch can be constructed with all three fields and each is
        accessible by name.
        """
        B, T, V = 4, 32, 1024
        input_ids = torch.zeros(B, T, dtype=torch.long)
        target_ids = torch.ones(B, T, dtype=torch.long)
        mask = torch.ones(B, T, dtype=torch.long)

        batch = TrainingBatch(
            input_ids=input_ids,
            target_ids=target_ids,
            attention_mask=mask,
        )
        assert batch.input_ids is input_ids
        assert batch.target_ids is target_ids
        assert batch.attention_mask is mask

    def test_creation_without_mask(self):
        """
        attention_mask defaults to None; the batch is valid without it.
        """
        B, T = 2, 16
        batch = TrainingBatch(
            input_ids=torch.zeros(B, T, dtype=torch.long),
            target_ids=torch.zeros(B, T, dtype=torch.long),
        )
        assert batch.attention_mask is None

    def test_fields_are_tensors(self):
        """input_ids and target_ids must be torch.Tensor instances."""
        batch = _make_batch()
        assert isinstance(batch.input_ids, torch.Tensor)
        assert isinstance(batch.target_ids, torch.Tensor)

    def test_attention_mask_is_tensor_or_none(self):
        """attention_mask is either a Tensor or None."""
        batch_with_mask = _make_batch(include_mask=True)
        batch_no_mask = _make_batch(include_mask=False)
        assert isinstance(batch_with_mask.attention_mask, torch.Tensor)
        assert batch_no_mask.attention_mask is None

    @pytest.mark.parametrize("batch_size,seq_len", [
        (1, 1),
        (1, 64),
        (8, 128),
        (32, 512),
    ])
    def test_creation_various_shapes(self, batch_size: int, seq_len: int):
        """TrainingBatch accepts a wide range of valid shapes."""
        batch = _make_batch(batch_size=batch_size, seq_len=seq_len)
        assert batch.input_ids.shape == (batch_size, seq_len)
        assert batch.target_ids.shape == (batch_size, seq_len)


# ===========================================================================
# Tests: computed properties
# ===========================================================================


class TestTrainingBatchShapes:
    """Verify the batch_size and seq_len computed properties."""

    def test_batch_size_matches_first_dim(self):
        """batch_size property returns input_ids.shape[0]."""
        for B in [1, 4, 8, 16]:
            batch = _make_batch(batch_size=B, seq_len=32)
            assert batch.batch_size == B, (
                f"Expected batch_size={B}, got {batch.batch_size}"
            )

    def test_seq_len_matches_second_dim(self):
        """seq_len property returns input_ids.shape[1]."""
        for T in [8, 32, 128, 512]:
            batch = _make_batch(batch_size=4, seq_len=T)
            assert batch.seq_len == T, (
                f"Expected seq_len={T}, got {batch.seq_len}"
            )

    def test_properties_are_int(self):
        """batch_size and seq_len must be plain Python ints."""
        batch = _make_batch(batch_size=4, seq_len=32)
        assert isinstance(batch.batch_size, int)
        assert isinstance(batch.seq_len, int)

    def test_batch_size_reflects_input_ids(self):
        """
        batch_size is derived from input_ids, not target_ids.

        Constructing a batch with mismatched shapes is a programming error,
        but the property itself reads from input_ids.
        """
        B, T = 6, 20
        batch = TrainingBatch(
            input_ids=torch.zeros(B, T, dtype=torch.long),
            target_ids=torch.zeros(B, T, dtype=torch.long),
        )
        assert batch.batch_size == B
        assert batch.seq_len == T


# ===========================================================================
# Tests: no .to() method (document the absence, prevent false assumptions)
# ===========================================================================


class TestTrainingBatchNoToMethod:
    """
    TrainingBatch is a plain @dataclass — it does NOT have a .to() method.

    Moving to device must be done field-by-field.  These tests document this
    interface so refactoring cannot accidentally introduce/remove the method
    without a test failure.
    """

    def test_no_to_method(self):
        """
        TrainingBatch does not expose a .to() method.

        If this test fails after a refactor it means .to() was added — the
        test_to_device test below should then be updated and enabled.
        """
        batch = _make_batch()
        assert not hasattr(batch, "to"), (
            "TrainingBatch gained a .to() method. "
            "Update test_batch_types.py: enable test_training_batch_to_device."
        )

    def test_manual_device_move(self):
        """
        Demonstrate the correct way to move a TrainingBatch to a different
        device: construct a new one with tensors moved field-by-field.
        """
        batch_cpu = _make_batch(device="cpu")
        # Manual move pattern used throughout the codebase
        batch_moved = TrainingBatch(
            input_ids=batch_cpu.input_ids.clone(),
            target_ids=batch_cpu.target_ids.clone(),
            attention_mask=(
                batch_cpu.attention_mask.clone()
                if batch_cpu.attention_mask is not None
                else None
            ),
        )
        assert batch_moved.input_ids.device == batch_cpu.input_ids.device
        assert batch_moved.batch_size == batch_cpu.batch_size
        assert batch_moved.seq_len == batch_cpu.seq_len

    @pytest.mark.gpu
    def test_training_batch_fields_on_cuda(self):
        """
        On GPU, tensors passed into TrainingBatch must already be on CUDA.
        Verify the batch reports the correct properties once on device.
        """
        B, T = 4, 32
        device = "cuda"
        batch = _make_batch(batch_size=B, seq_len=T, device=device)
        assert batch.input_ids.device.type == "cuda"
        assert batch.target_ids.device.type == "cuda"
        assert batch.batch_size == B
        assert batch.seq_len == T


# ===========================================================================
# Tests: construction from dict (no from_dict method — document absence)
# ===========================================================================


class TestTrainingBatchFromDict:
    """
    TrainingBatch does NOT have a ``from_dict`` class method.

    It is a plain ``@dataclass``.  The only supported construction pattern is
    passing keyword arguments directly to the constructor.  These tests
    document this so callers do not assume a helper method exists.
    """

    def test_no_from_dict_classmethod(self):
        """TrainingBatch does not expose a from_dict classmethod."""
        assert not hasattr(TrainingBatch, "from_dict"), (
            "TrainingBatch gained a from_dict method. "
            "Update test_batch_types.py to test it."
        )

    def test_construction_from_dict_via_kwargs(self):
        """
        The idiomatic way to build a TrainingBatch from a dict is via **kwargs
        unpacking.  This test verifies that pattern works.
        """
        B, T = 4, 16
        data = {
            "input_ids": torch.zeros(B, T, dtype=torch.long),
            "target_ids": torch.ones(B, T, dtype=torch.long),
            "attention_mask": torch.ones(B, T, dtype=torch.long),
        }
        batch = TrainingBatch(**data)
        assert batch.batch_size == B
        assert batch.seq_len == T
        assert torch.equal(batch.target_ids, data["target_ids"])

    def test_construction_from_dict_minimal(self):
        """
        Minimal construction via kwargs (no attention_mask) also works.
        """
        B, T = 2, 8
        data = {
            "input_ids": torch.zeros(B, T, dtype=torch.long),
            "target_ids": torch.zeros(B, T, dtype=torch.long),
        }
        batch = TrainingBatch(**data)
        assert batch.attention_mask is None
        assert batch.batch_size == B


# ===========================================================================
# Tests: data integrity
# ===========================================================================


class TestTrainingBatchDataIntegrity:
    """Verify the batch stores the exact tensors passed in."""

    def test_input_ids_preserved(self):
        """input_ids tensor is stored exactly as provided (not copied)."""
        ids = torch.arange(16, dtype=torch.long).unsqueeze(0).expand(4, -1)
        batch = TrainingBatch(input_ids=ids, target_ids=ids.clone())
        assert torch.equal(batch.input_ids, ids)

    def test_target_ids_independent_of_input_ids(self):
        """
        input_ids and target_ids are stored as separate references.

        Modifying one should not affect the other (standard Python reference
        semantics, but important for correctness in LM training).
        """
        B, T = 2, 8
        input_ids = torch.zeros(B, T, dtype=torch.long)
        target_ids = torch.ones(B, T, dtype=torch.long)
        batch = TrainingBatch(input_ids=input_ids, target_ids=target_ids)
        # Mutate the original; dataclass stores references, so mutation IS visible
        # — this test just documents that input_ids and target_ids are different objects
        assert not torch.equal(batch.input_ids, batch.target_ids)

    def test_deterministic_rng_produces_same_batch(self):
        """
        Two batches created with the same seed should have identical tensors.
        """
        b1 = _make_batch(seed=99)
        b2 = _make_batch(seed=99)
        assert torch.equal(b1.input_ids, b2.input_ids)
        assert torch.equal(b1.target_ids, b2.target_ids)

    def test_different_seeds_produce_different_batches(self):
        """Different seeds should produce non-equal batches (statistical check)."""
        b1 = _make_batch(seed=1)
        b2 = _make_batch(seed=2)
        # Extremely unlikely to be equal with 4*32 random tokens
        assert not torch.equal(b1.input_ids, b2.input_ids)
