"""
Tests for the masked-vocabulary subsystem (CompactTokenizer + vocab map).

Uses the REAL augmented StarCoder2 tokenizer (session fixtures in conftest.py)
so that id assignments, byte-level BPE quirks and special-token registration
are exactly what training sees.
"""

import numpy as np
import pytest
import torch

from conftest import OLYMPIAD_SAMPLES

from olympiad_data.vocab import (
    CompactTokenizer,
    CompactVocabOOVError,
    load_vocab_map,
)


# ===========================================================================
# Map artifact invariants
# ===========================================================================

class TestVocabMapArtifact:
    def test_load_and_shapes(self, base_tokenizer, map_dir):
        vm = load_vocab_map(map_dir)
        assert vm.full_size == len(base_tokenizer)
        assert vm.compact_size == int((vm.full_to_compact >= 0).sum())
        assert vm.full_to_compact.dtype == np.int32
        assert vm.compact_to_full.dtype == np.int32

    def test_compact_ids_dense_and_ordered(self, map_dir):
        vm = load_vocab_map(map_dir)
        # compact_to_full strictly ascending (compact order = full-id order)
        assert np.all(np.diff(vm.compact_to_full) > 0)
        # dense: exact inverse round-trip
        assert np.array_equal(
            vm.full_to_compact[vm.compact_to_full],
            np.arange(vm.compact_size, dtype=np.int32),
        )


# ===========================================================================
# Size surface (defeats the model-recreate guard)
# ===========================================================================

class TestSizeSurface:
    def test_len_is_compact_size(self, compact_tokenizer, map_dir):
        vm = load_vocab_map(map_dir)
        assert len(compact_tokenizer) == vm.compact_size
        assert compact_tokenizer.vocab_size == vm.compact_size
        # Sanity: compact vocab is dramatically smaller than full
        assert len(compact_tokenizer) < len(compact_tokenizer.base_tokenizer) // 10

    def test_mismatched_base_rejected(self, map_dir):
        """A map built for 49,169 must reject a differently-sized tokenizer."""

        class FakeTokenizer:
            def __len__(self):
                return 123

        with pytest.raises(ValueError, match="full vocab size"):
            CompactTokenizer(FakeTokenizer(), map_dir)


# ===========================================================================
# Round-trip encode/decode identity vs the base tokenizer
# ===========================================================================

class TestRoundTrip:
    @pytest.mark.parametrize("idx", range(len(OLYMPIAD_SAMPLES)))
    def test_encode_matches_base_through_map(
        self, idx, base_tokenizer, compact_tokenizer, map_dir
    ):
        vm = load_vocab_map(map_dir)
        text = OLYMPIAD_SAMPLES[idx]
        base_ids = base_tokenizer.encode(text, add_special_tokens=True)
        compact_ids = compact_tokenizer.encode(text, add_special_tokens=True)
        assert len(compact_ids) == len(base_ids)
        assert vm.compact_to_full[compact_ids].tolist() == base_ids

    @pytest.mark.parametrize("idx", range(len(OLYMPIAD_SAMPLES)))
    def test_decode_identity(self, idx, base_tokenizer, compact_tokenizer):
        text = OLYMPIAD_SAMPLES[idx]
        base_ids = base_tokenizer.encode(text, add_special_tokens=True)
        compact_ids = compact_tokenizer.encode(text, add_special_tokens=True)
        assert compact_tokenizer.decode(compact_ids) == base_tokenizer.decode(base_ids)

    def test_call_matches_encode_and_offsets_passthrough(
        self, base_tokenizer, compact_tokenizer
    ):
        text = OLYMPIAD_SAMPLES[0]
        enc = compact_tokenizer(
            text, return_tensors=None, return_offsets_mapping=True,
            add_special_tokens=True,
        )
        assert enc["input_ids"] == compact_tokenizer.encode(text)
        base_enc = base_tokenizer(
            text, return_tensors=None, return_offsets_mapping=True,
            add_special_tokens=True,
        )
        # Offsets are char-level: unaffected by the id remap
        assert list(enc["offset_mapping"]) == list(base_enc["offset_mapping"])

    def test_tensor_remap(self, base_tokenizer, compact_tokenizer):
        text = OLYMPIAD_SAMPLES[2]
        enc = compact_tokenizer(text, return_tensors="pt")
        assert isinstance(enc["input_ids"], torch.Tensor)
        base_enc = base_tokenizer(text, return_tensors="pt")
        decoded = compact_tokenizer.batch_decode(enc["input_ids"])
        base_decoded = base_tokenizer.batch_decode(base_enc["input_ids"])
        assert decoded == base_decoded

    def test_shard_manager_tokenize_shape(self, compact_tokenizer):
        """The exact __call__ signature ShardManager._tokenize uses works."""
        text = OLYMPIAD_SAMPLES[3]
        enc = compact_tokenizer(
            text, return_tensors=None, return_offsets_mapping=True,
            add_special_tokens=True,
        )
        assert isinstance(enc["input_ids"], list)
        assert all(isinstance(i, int) for i in enc["input_ids"])
        assert max(enc["input_ids"]) < len(compact_tokenizer)


# ===========================================================================
# OOV: hard error, never silent UNK
# ===========================================================================

class TestOOV:
    @pytest.mark.parametrize(
        "text",
        [
            " express",
            "express",
            " expressing",
            "Express in simplest form",
            " Express in simplest form",
            "()",
            " ()",
        ],
    )
    def test_curriculum_phrase_bank_language_is_force_included(
        self, text, base_tokenizer, map_dir
    ):
        vm = load_vocab_map(map_dir)
        full_ids = base_tokenizer.encode(text, add_special_tokens=False)

        assert full_ids
        assert all(vm.full_to_compact[full_id] >= 0 for full_id in full_ids)

    def test_encode_oov_hard_error_names_token(self, compact_tokenizer):
        # 'zygomorphic' guaranteed outside the olympiad map
        with pytest.raises(CompactVocabOOVError) as exc_info:
            compact_tokenizer.encode("zygomorphic flowers")
        msg = str(exc_info.value)
        assert "full_id=" in msg
        assert "token=" in msg

    def test_call_oov_hard_error(self, compact_tokenizer):
        with pytest.raises(CompactVocabOOVError):
            compact_tokenizer("import numpy as np  # definitely not curriculum")

    def test_decode_rejects_ignore_index(self, compact_tokenizer):
        """-100 labels must never reach decode; loud error, not aliasing."""
        with pytest.raises(CompactVocabOOVError, match="-100|out of range"):
            compact_tokenizer.decode([0, -100, 1])

    def test_decode_rejects_full_vocab_ids(self, compact_tokenizer):
        """Full-vocab ids (>= V_c) fed to decode are caught, not aliased."""
        with pytest.raises(CompactVocabOOVError):
            compact_tokenizer.decode([len(compact_tokenizer) + 5])


# ===========================================================================
# Special-token resolution in compact space
# ===========================================================================

class TestSpecialTokens:
    @pytest.mark.parametrize("token", ["<|A|>", "<|/A|>", "<|S|>", "<|/S|>", "<|pad|>"])
    def test_special_token_compact_ids(self, token, base_tokenizer, compact_tokenizer, map_dir):
        vm = load_vocab_map(map_dir)
        full_id = base_tokenizer.convert_tokens_to_ids(token)
        compact_id = compact_tokenizer.convert_tokens_to_ids(token)
        assert compact_id == int(vm.full_to_compact[full_id])
        assert 0 <= compact_id < len(compact_tokenizer)
        # Round-trip back to the token string
        assert compact_tokenizer.convert_ids_to_tokens(compact_id) == token

    def test_pad_and_eos_ids_compact(self, base_tokenizer, compact_tokenizer, map_dir):
        vm = load_vocab_map(map_dir)
        assert compact_tokenizer.pad_token == base_tokenizer.pad_token == "<|pad|>"
        assert compact_tokenizer.pad_token_id == int(
            vm.full_to_compact[base_tokenizer.pad_token_id]
        )
        assert compact_tokenizer.eos_token_id == int(
            vm.full_to_compact[base_tokenizer.eos_token_id]
        )
        assert compact_tokenizer.pad_token_id < len(compact_tokenizer)
        assert compact_tokenizer.eos_token_id < len(compact_tokenizer)

    def test_all_special_ids_compact(self, compact_tokenizer):
        ids = compact_tokenizer.all_special_ids
        assert len(ids) > 0
        assert all(0 <= i < len(compact_tokenizer) for i in ids)

    def test_s_token_lookup_replaces_hardcode(self, base_tokenizer, compact_tokenizer):
        """The train_olympiad.py:1980 bugfix path: <|S|> via lookup, not 49152."""
        assert base_tokenizer.convert_tokens_to_ids("<|S|>") == 49152
        compact_s = compact_tokenizer.convert_tokens_to_ids("<|S|>")
        assert compact_s != 49152
        assert compact_s < len(compact_tokenizer)

    def test_add_special_tokens_existing_noop(self, compact_tokenizer):
        assert compact_tokenizer.add_special_tokens(
            {"additional_special_tokens": ["<|A|>", "<|/A|>"]}
        ) == 0

    def test_add_special_tokens_new_rejected(self, compact_tokenizer):
        with pytest.raises(RuntimeError, match="frozen"):
            compact_tokenizer.add_special_tokens(
                {"additional_special_tokens": ["<|brand_new_token|>"]}
            )


# ===========================================================================
# get_vocab / AnswerTokenWeighter integration
# ===========================================================================

class TestVocabDict:
    def test_get_vocab_is_compact(self, compact_tokenizer, map_dir):
        vm = load_vocab_map(map_dir)
        vocab = compact_tokenizer.get_vocab()
        assert len(vocab) == vm.compact_size
        ids = sorted(vocab.values())
        assert ids == list(range(vm.compact_size))

    def test_answer_weighter_resolves_tags(self, compact_tokenizer):
        """AnswerTokenWeighter finds <|A|>/<|/A|> through the wrapper."""
        from olympiad_data.training.answer_weighter import AnswerTokenWeighter

        weighter = AnswerTokenWeighter(compact_tokenizer, answer_weight=10.0)
        vocab = compact_tokenizer.get_vocab()
        assert weighter.answer_start_id == vocab["<|A|>"]
        assert weighter.answer_end_id == vocab["<|/A|>"]
        assert weighter.answer_start_id < len(compact_tokenizer)

    def test_answer_weighter_weights_answer_region(self, compact_tokenizer):
        """End-to-end: weights land on tokens between compact tag ids."""
        from olympiad_data.training.answer_weighter import AnswerTokenWeighter

        weighter = AnswerTokenWeighter(
            compact_tokenizer, answer_weight=10.0, default_weight=1.0
        )
        ids = compact_tokenizer.encode(
            "$4 + 4$?\n<|S|>\n<|0|> 8\n<|/S|>\n<|A|>8<|/A|>"
        )
        labels = torch.tensor([ids], dtype=torch.long)
        weights = weighter.get_weights_for_batch(labels.clone(), labels)
        start = ids.index(weighter.answer_start_id)
        end = ids.index(weighter.answer_end_id)
        assert end - start >= 2  # at least one answer token between tags
        answer_weights = weights[0, start + 1:end]
        assert torch.all(answer_weights == 10.0)
        assert torch.all(weights[0, :start] <= 1.0)


# ===========================================================================
# Vocab mask + MaskedTokenizer interop
# ===========================================================================

class TestMaskSurface:
    def test_get_vocab_mask_all_true(self, compact_tokenizer):
        mask = compact_tokenizer.get_vocab_mask()
        assert mask.dtype == torch.bool
        assert mask.shape == (len(compact_tokenizer),)
        assert bool(mask.all())

    def test_masked_tokenizer_wraps_compact(self, compact_tokenizer):
        """MaskedTokenizer over CompactTokenizer: mask sized V_c, no new tokens."""
        from olympiad_data.datasets.tokenizer import MaskedTokenizer

        size_before = len(compact_tokenizer)
        masked = MaskedTokenizer(compact_tokenizer, tier=2)
        assert len(compact_tokenizer) == size_before  # nothing added
        mask = masked.get_vocab_mask()
        assert mask.shape == (size_before,)
        # Tier 2 allows digits/operators but not the full compact vocab
        assert 0 < int(mask.sum()) <= size_before
        # Structure tokens allowed at tier 2 (special ids never masked)
        vocab = compact_tokenizer.get_vocab()
        assert bool(mask[vocab["<|A|>"]])
        assert bool(mask[vocab["<|pad|>"]])

    def test_masked_tokenizer_base_accessor(self, compact_tokenizer):
        """ShardManager unwraps exactly one layer: gets the CompactTokenizer."""
        from olympiad_data.datasets.tokenizer import MaskedTokenizer

        masked = MaskedTokenizer(compact_tokenizer, tier=10)
        assert masked.get_base_tokenizer() is compact_tokenizer

    def test_tier10_generation_mask_is_full_vocabulary(self, compact_tokenizer):
        from olympiad_data.datasets.tokenizer import MaskedTokenizer

        masked = MaskedTokenizer(compact_tokenizer, tier=10)
        mask = masked.get_vocab_mask()
        assert mask.shape == (len(compact_tokenizer),)
        assert bool(mask.all())
