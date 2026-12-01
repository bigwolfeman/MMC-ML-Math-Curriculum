"""
Vocabulary map construction for the masked-vocabulary subsystem.

Builds the ``full_to_compact`` / ``compact_to_full`` arrays from a token
histogram observed over the real training tokenization path, plus a
belt-and-suspenders force-include set (special tokens, digits, digit pairs/
triples, math and punctuation characters).

The tokenizer construction here (``build_augmented_tokenizer``) is the single
source of truth shared by the training harness
(``train_olympiad.create_curriculum_training_system``), the map build script
(``scripts/build_vocab_map.py``) and the tests — the map is only valid if it
was built with the identical tokenizer and formatting path.
"""

from __future__ import annotations

import json
import re
import string
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

import numpy as np

from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.record_format import (
    MODE_THINK_BOXED,
    RecordFormatConfig,
    add_record_tokens,
)
from olympiad_data.vocab.compact_tokenizer import (
    COMPACT_TO_FULL_FILENAME,
    FULL_TO_COMPACT_FILENAME,
    META_FILENAME,
)


__all__ = [
    "build_augmented_tokenizer",
    "force_include_token_ids",
    "build_vocab_map_arrays",
    "save_vocab_map",
]


# Digit runs that exist as single BPE tokens ("7", "12", "100", ...).
_DIGIT_RUN_RE = re.compile(r"^[0-9]{1,3}$")

# Single characters always included regardless of observation: ASCII digits,
# ASCII punctuation, and the UTF-8 math symbols used by the curriculum tiers
# (see MaskedTokenizer TIER_TOKENS in olympiad_data/datasets/tokenizer.py).
_FORCE_SINGLE_CHARS: Set[str] = (
    set(string.digits)
    | set(string.punctuation)
    | set("×÷·±≈√°≡∤→π∠△")
)

# Byte-level BPE markers: "Ġ" encodes a leading space, "Ċ" a newline.
_BPE_SPACE = "Ġ"  # Ġ
_BPE_NEWLINE = "Ċ"  # Ċ
_FORCE_EXACT_TOKENS: Set[str] = {_BPE_SPACE, _BPE_NEWLINE}
_CURRICULUM_NLP_FORCE_TEXTS: Tuple[str, ...] = (
    # These lower-case forms occur in generated prose such as "to express" and
    # tokenize differently from phrase-bank starters like "Express".
    "express",
    "expressing",
    "expressed",
    # Stage 6 system prompts include sentence-start "Eliminate ..." and
    # lower-case elimination wording; BPE splits those differently.
    "eliminate",
    "Eliminate",
    "eliminating",
    "Eliminating",
    "eliminated",
    "Eliminated",
    "elimination",
    "Elimination",
    "remove",
    "Remove",
    "removing",
    "Removing",
    "removed",
    "Removed",
    "removal",
    "Removal",
    "accept",
    "Accept",
    "accepts",
    "Accepts",
    "accepted",
    "Accepted",
    "accepting",
    "Accepting",
    "acceptable",
    "Acceptable",
    # Terms observed in current generated DSL/question surfaces during compact
    # vocab audits. These are finite curriculum text, not open prose.
    "above",
    "Answer",
    "augment",
    "delay",
    "dimensions",
    "expr",
    "fail",
    "forall",
    "lane",
    "marker",
    "precise",
    "precision",
    "prior",
    "sending",
    "singular",
    "skipping",
    "smallest",
    "task",
    "transitions",
    "vars",
    "weights",
    "wide",
    " —",
)
_CURRICULUM_LITERAL_FORCE_TEXTS: Tuple[str, ...] = (
    # Punctuation/DSL fragments observed in generated curriculum audits. These
    # are finite emitted surfaces; do not broaden this to every code-like BPE
    # punctuation run in the base tokenizer.
    "();",
    "().",
    "])",
    "())",
    "').",
    " ($",
    "'.",
    "!!",
    "()",
    " ()",
    ")).",
    "(!",
    "()).",
    "!(",
    ")|",
    "'):",
    ")):",
    "]).",
    "|(",
    " expr",
    "]):",
    "')):",
    "')).",
    ")<",
    "]])",
    "')),",
    ")&",
    "')))",
    ",)",
    "=.",
    "))).",
    "&(",
    "=()",
    "$)",
    "]]):",
    "=[];",
    "()):",
)


def build_augmented_tokenizer(
    tokenizer_name: str = "bigcode/starcoder2-15b",
    format_mode: str = "structured",
    verbose: bool = False,
    record_format: RecordFormatConfig | None = None,
    local_files_only: bool = False,
) -> Tuple[Any, ProblemFormatter]:
    """
    Build the augmented base tokenizer exactly as training does.

    The trainer (``train_olympiad.create_curriculum_training_system``), the
    parallel shard workers and the tool-record drawer all build their
    tokenizer here, so they cannot disagree about a token id.

    ``record_format`` absent or ``mode: tags``: load the base tokenizer, add
    the formatter's special tokens (17 in structured mode -> vocab 49,169 for
    StarCoder2), and point the pad token at ``<|pad|>``.

    ``record_format.mode: think_boxed`` (the SmolLM2 runs): add exactly the
    configured record tokens (``<think>``, ``</think>``, ``<tool_call>``,
    ``</tool_call>`` by default) and nothing else; the formatter renders with
    the base tokenizer's own EOS string. A base without a pad token pads with
    its EOS id; pad positions carry label -100 and attention 0, so padding
    never trains. ``core.record_format.record_token_manifest`` reads the ids
    back for the run manifest.

    Args:
        tokenizer_name: HuggingFace tokenizer identifier.
        format_mode: ProblemFormatter mode ("structured" or "minimal"); must
            stay "structured" when ``record_format`` is think_boxed.
        verbose: Print construction details.
        record_format: the ``record_format`` config block, or None (tags).
        local_files_only: load only from the local HF cache.

    Returns:
        Tuple of (augmented tokenizer, formatter).
    """
    from transformers import AutoTokenizer

    base_tokenizer = AutoTokenizer.from_pretrained(tokenizer_name, local_files_only=local_files_only)

    if record_format is not None and record_format.enabled:
        if format_mode != "structured":
            raise ValueError(
                f"format_mode={format_mode!r} conflicts with record_format.mode="
                f"{record_format.mode!r}; the think_boxed record replaces the structured one"
            )
        if not base_tokenizer.eos_token:
            raise ValueError(f"tokenizer {tokenizer_name} has no EOS token for the record format")
        bound = record_format.bind(base_tokenizer.eos_token)
        added = add_record_tokens(base_tokenizer, bound)
        if base_tokenizer.pad_token is None:
            base_tokenizer.pad_token = base_tokenizer.eos_token
        formatter = ProblemFormatter(format_mode=MODE_THINK_BOXED, record_format=bound)
        if verbose:
            print(
                f"[*] Record format {MODE_THINK_BOXED}: added {added} "
                f"(vocab {len(base_tokenizer)}), EOS {bound.eos_token!r} "
                f"(id {base_tokenizer.eos_token_id}), pad id {base_tokenizer.pad_token_id}"
            )
        return base_tokenizer, formatter

    formatter = ProblemFormatter(format_mode=format_mode)
    special_tokens = formatter.get_special_tokens_list()
    num_added = base_tokenizer.add_special_tokens(
        {"additional_special_tokens": special_tokens}
    )
    if verbose:
        print(
            f"[*] Added {num_added} special tokens, vocab size: {len(base_tokenizer)}"
        )

    # Pad token must be the dedicated <|pad|> token, NOT eos (padding must not
    # teach the model that EOS can follow EOS).
    pad_token = "<|pad|>"
    if pad_token in base_tokenizer.get_vocab():
        base_tokenizer.pad_token = pad_token
        base_tokenizer.pad_token_id = base_tokenizer.convert_tokens_to_ids(pad_token)
        if verbose:
            print(
                f"[*] Pad token set to {pad_token} (id={base_tokenizer.pad_token_id})"
            )
    elif base_tokenizer.pad_token is None:
        base_tokenizer.pad_token = base_tokenizer.eos_token
        base_tokenizer.pad_token_id = base_tokenizer.eos_token_id
        if verbose:
            print("[!] Warning: <|pad|> not found, using eos_token for padding")

    return base_tokenizer, formatter


def force_include_token_ids(tokenizer: Any, formatter: ProblemFormatter) -> Set[int]:
    """
    Compute the set of token ids that are always included in the map.

    Included regardless of observation frequency:
        - All formatter special tokens (structure, control, step tokens).
        - All tokenizer special ids (covers base-model specials, pad, eos).
        - Every vocab token whose form (after stripping the byte-level BPE
          space marker) is a 1-3 digit run — single digits AND digit pairs/
          triples that exist as single tokens.
        - Every single-character token in the digit/punctuation/math charset.
        - The bare space and newline marker tokens.
        - Every token used by finite phrase-bank variants, in both sentence-start
          and leading-space positions. These are curriculum text, not open NLP.

    Args:
        tokenizer: Augmented base tokenizer.
        formatter: ProblemFormatter whose special tokens must survive.

    Returns:
        Set of full token ids.
    """
    forced: Set[int] = set()
    vocab_size = len(tokenizer)

    def _add(token_id: Any) -> None:
        if token_id is not None and 0 <= int(token_id) < vocab_size:
            forced.add(int(token_id))

    # Formatter special tokens (17 in structured mode).
    for token in formatter.get_special_tokens_list():
        _add(tokenizer.convert_tokens_to_ids(token))

    # All registered special ids (base model specials + added ones).
    for token_id in tokenizer.all_special_ids:
        _add(token_id)

    # Pad / EOS explicitly (belt and suspenders).
    _add(tokenizer.pad_token_id)
    _add(tokenizer.eos_token_id)

    # Vocab scan: digit runs, math/punct single chars, whitespace markers.
    for token, token_id in tokenizer.get_vocab().items():
        if token in _FORCE_EXACT_TOKENS:
            _add(token_id)
            continue
        clean = token.lstrip(_BPE_SPACE)
        if _DIGIT_RUN_RE.match(clean):
            _add(token_id)
        elif len(clean) == 1 and clean in _FORCE_SINGLE_CHARS:
            _add(token_id)

    for text in _curriculum_nlp_force_texts():
        for token_id in tokenizer.encode(text, add_special_tokens=False):
            _add(token_id)

    return forced


def _curriculum_nlp_force_texts() -> Tuple[str, ...]:
    from olympiad_data.language import PHRASE_BANKS

    texts: Set[str] = set()
    for variants in PHRASE_BANKS.values():
        for phrase in variants:
            if not isinstance(phrase, str) or not phrase:
                continue
            texts.add(phrase)
            texts.add(f" {phrase}")
    for phrase in _CURRICULUM_NLP_FORCE_TEXTS:
        texts.add(phrase)
        texts.add(f" {phrase}")
    for phrase in _CURRICULUM_LITERAL_FORCE_TEXTS:
        texts.add(phrase)
    return tuple(sorted(texts))


def build_vocab_map_arrays(
    histogram: np.ndarray,
    forced_ids: Set[int],
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Build the map arrays from an observation histogram plus forced ids.

    Compact ids are assigned in ascending full-id order (deterministic).

    Args:
        histogram: int64 array [V_full] of observed token counts.
        forced_ids: Full ids always included regardless of counts.

    Returns:
        Tuple of (full_to_compact int32 [V_full] with -1 for unmapped,
        compact_to_full int32 [V_c]).
    """
    v_full = int(histogram.shape[0])
    included = np.zeros(v_full, dtype=bool)
    included[histogram > 0] = True
    if forced_ids:
        forced_arr = np.fromiter(forced_ids, dtype=np.int64)
        if forced_arr.min() < 0 or forced_arr.max() >= v_full:
            raise ValueError("forced_ids contains out-of-range token ids")
        included[forced_arr] = True

    compact_to_full = np.nonzero(included)[0].astype(np.int32)
    full_to_compact = np.full(v_full, -1, dtype=np.int32)
    full_to_compact[compact_to_full] = np.arange(
        compact_to_full.shape[0], dtype=np.int32
    )
    return full_to_compact, compact_to_full


def save_vocab_map(
    out_dir: Path,
    full_to_compact: np.ndarray,
    compact_to_full: np.ndarray,
    meta: Dict[str, Any],
    histogram: np.ndarray | None = None,
) -> None:
    """
    Persist a vocab map artifact directory.

    Args:
        out_dir: Destination directory (created if needed).
        full_to_compact: int32 [V_full] map, -1 for unmapped.
        compact_to_full: int32 [V_c] inverse map.
        meta: Build metadata (JSON-serializable).
        histogram: Optional full-vocab counts; if given, per-compact-id counts
            are saved as ``token_counts.i64.npy`` for later analysis.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    np.save(out_dir / FULL_TO_COMPACT_FILENAME, full_to_compact.astype(np.int32))
    np.save(out_dir / COMPACT_TO_FULL_FILENAME, compact_to_full.astype(np.int32))
    if histogram is not None:
        np.save(
            out_dir / "token_counts.i64.npy",
            histogram[compact_to_full].astype(np.int64),
        )
    with open(out_dir / META_FILENAME, "w") as f:
        json.dump(meta, f, indent=2, sort_keys=True)
