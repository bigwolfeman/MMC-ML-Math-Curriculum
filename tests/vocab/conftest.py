"""
Shared fixtures for masked-vocabulary subsystem tests.

Builds the real augmented StarCoder2 tokenizer once per session (may download
from the HF hub on first run; normally cached) and a compact vocab map from a
small olympiad-style corpus, exercising the same builder code as
scripts/build_vocab_map.py.
"""

import sys
from pathlib import Path

import numpy as np
import pytest

# ---------------------------------------------------------------------------
# Make src/ importable regardless of how pytest is invoked
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent.parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))


# Olympiad-style strings covering questions, scratchpad traces and answers.
OLYMPIAD_SAMPLES = [
    "$47 + 38$?\n<|S|>\n<|0|> 47 + 38\n<|1|> C:0110\n<|2|> 85\n<|/S|>\n<|A|>85<|/A|>",
    "$1,000 - 258$?\n<|S|>\n<|0|> B:0110\n<|1|> 742\n<|/S|>\n<|A|>742<|/A|>",
    "$7x - 18 = 3x + 14$\n<|S|>\n<|0|> 7x - 3x = 14 + 18\n<|1|> 4x = 32\n"
    "<|2|> x = 32 / 4\n<|3|> x = 8\n<|/S|>\n<|A|>8<|/A|>",
    "Compute $\\frac{3}{4} \\times \\frac{8}{9}$.\n<|S|>\n<|0|> \\frac{3 \\times 8}"
    "{4 \\times 9}\n<|1|> \\frac{24}{36}\n<|2|> \\frac{2}{3}\n<|/S|>\n<|A|>\\frac{2}{3}<|/A|>",
    "given: cyclic(ABCD)\ngoal: BD\nuse: ptolemy(ABCD)\n"
    "AC * BD = AB * CD + BC * DA\n1,000 * BD = 600 * 600 + 800 * 800\nBD = 1,000",
    "What is $\\gcd(84, 126)$?\n<|S|>\n<|0|> 126 = 1 * 84 + 42\n"
    "<|1|> 84 = 2 * 42 + 0\n<|/S|>\n<|A|>42<|/A|>",
    "$-3.5 \\times 2.4$?\n<|S|>\n<|0|> sign: -\n<|1|> 35 * 24 = 840\n"
    "<|2|> shift 2\n<|3|> -8.40\n<|/S|>\n<|A|>-8.4<|/A|>",
]


@pytest.fixture(scope="session")
def base_tokenizer():
    """Real augmented StarCoder2 tokenizer (identical to training)."""
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, formatter = build_augmented_tokenizer()
    tokenizer._test_formatter = formatter  # stash for map building
    return tokenizer


@pytest.fixture(scope="session")
def map_dir(base_tokenizer, tmp_path_factory) -> Path:
    """Compact vocab map built from OLYMPIAD_SAMPLES + force-includes."""
    from olympiad_data.vocab import (
        build_vocab_map_arrays,
        force_include_token_ids,
        save_vocab_map,
    )

    histogram = np.zeros(len(base_tokenizer), dtype=np.int64)
    for text in OLYMPIAD_SAMPLES:
        ids = base_tokenizer.encode(text, add_special_tokens=True)
        histogram += np.bincount(ids, minlength=len(base_tokenizer))

    forced = force_include_token_ids(base_tokenizer, base_tokenizer._test_formatter)
    f2c, c2f = build_vocab_map_arrays(histogram, forced)

    out_dir = tmp_path_factory.mktemp("vocab_map") / "v_test"
    save_vocab_map(
        out_dir, f2c, c2f,
        meta={"version": "v_test", "full_vocab_size": len(base_tokenizer),
              "compact_vocab_size": int(c2f.shape[0])},
        histogram=histogram,
    )
    return out_dir


@pytest.fixture(scope="session")
def compact_tokenizer(base_tokenizer, map_dir):
    """CompactTokenizer wrapping the real tokenizer + built map."""
    from olympiad_data.vocab import CompactTokenizer

    return CompactTokenizer(base_tokenizer, map_dir)
