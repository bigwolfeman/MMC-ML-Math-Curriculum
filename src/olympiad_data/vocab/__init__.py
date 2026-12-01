"""
Masked-vocabulary subsystem (MORPH seed growth, Spec.md section 3).

Public surface:
    CompactTokenizer     - tokenizer wrapper exposing a dense compact vocab
    VocabMap             - loaded map artifact (full<->compact id arrays)
    load_vocab_map       - artifact loader with consistency checks
    CompactVocabOOVError - hard error raised on any unmapped token id
    build_augmented_tokenizer / force_include_token_ids /
    build_vocab_map_arrays / save_vocab_map - map construction helpers used
        by scripts/build_vocab_map.py and the test suite
"""

from olympiad_data.vocab.compact_tokenizer import (
    CompactTokenizer,
    CompactVocabOOVError,
    VocabMap,
    load_vocab_map,
)
from olympiad_data.vocab.map_builder import (
    build_augmented_tokenizer,
    build_vocab_map_arrays,
    force_include_token_ids,
    save_vocab_map,
)
from olympiad_data.vocab.compact_extend import (
    MORPH_SEED_VOCAB_TABLES,
    append_texts_to_vocab_map,
    expand_compact_checkpoint_state_in_memory,
    expand_compact_checkpoint_vocab,
    missing_full_token_ids,
)
from olympiad_data.vocab.runtime_resolver import (
    RuntimeVocabResolution,
    audit_stage_tokens,
    check_append_only_prefix,
    enumerate_runtime_stage_ids,
    require_append_only_prefix,
    resolve_runtime_vocab_map,
)

__all__ = [
    "CompactTokenizer",
    "CompactVocabOOVError",
    "VocabMap",
    "load_vocab_map",
    "build_augmented_tokenizer",
    "build_vocab_map_arrays",
    "force_include_token_ids",
    "save_vocab_map",
    "MORPH_SEED_VOCAB_TABLES",
    "append_texts_to_vocab_map",
    "expand_compact_checkpoint_state_in_memory",
    "expand_compact_checkpoint_vocab",
    "missing_full_token_ids",
    "RuntimeVocabResolution",
    "audit_stage_tokens",
    "check_append_only_prefix",
    "enumerate_runtime_stage_ids",
    "require_append_only_prefix",
    "resolve_runtime_vocab_map",
]
