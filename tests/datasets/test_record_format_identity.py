"""With record_format.mode=tags (the default), every formatter and shard output
is byte-identical to the code before the think_boxed format existed.

Three guards:

* golden digests over a fixed synthetic corpus (``_record_format_fixtures``:
  600 problems, 0-45 steps, unicode, braces, pre-wrapped answers), captured on
  HEAD 58a0a0d before the change: formatter structured and minimal modes, and
  the shard tokenizer (single and batched) under the SmolLM2 tag tokenizer;
* every registered stage at two sample seeds, formatted by today's formatter
  and by ``core/formatter.py`` as it was at 58a0a0d (read from git), compared
  text, indices and errors;
* the tag tokenizer build is unchanged (17 tokens, <|pad|>).
"""
from __future__ import annotations

import functools
import subprocess
import sys
import types
from pathlib import Path

import pytest

import _record_format_fixtures as fx
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.datasets.shard_manager import ShardManager

REPO = Path(__file__).resolve().parents[2]
BASE_COMMIT = "58a0a0d"

GOLDEN_STRUCTURED = ("bd206e31618c80a0712e6d7675c7504ec5aaed3d7ae09d5e08afb4d5b8ee105e", 600)
GOLDEN_MINIMAL = ("9885e5f7824c7f685100fa3c880e5c7be237bd410c8d5f5f221258f87473654c", 600)
GOLDEN_SHARD_TOKENIZE = ("17e834648609aa9e4a56a69937713f5f7f3b9cb35d82a1cc8f936c675764271b", 515)


@functools.lru_cache(maxsize=None)
def _tag_tokenizer():
    from olympiad_data.vocab import build_augmented_tokenizer

    return build_augmented_tokenizer(tokenizer_name=fx.SMOLLM2, local_files_only=True)


def test_formatter_modes_match_the_pre_change_golden():
    assert fx.format_digest(ProblemFormatter(), fx.corpus()) == GOLDEN_STRUCTURED
    assert fx.format_digest(ProblemFormatter(format_mode="minimal"), fx.corpus()) == GOLDEN_MINIMAL


def test_shard_tokenizer_matches_the_pre_change_golden():
    tokenizer, formatter = _tag_tokenizer()
    formatted = []
    for problem in fx.corpus():
        try:
            formatted.append(formatter.format(problem))
        except ValueError:
            continue
    me = fx.shard_self(tokenizer)
    assert fx.shard_tokenize_digest(lambda f: ShardManager._tokenize(me, f), formatted) == GOLDEN_SHARD_TOKENIZE
    batch = iter(ShardManager._tokenize_batch(me, formatted))
    assert fx.shard_tokenize_digest(lambda f: next(batch), formatted) == GOLDEN_SHARD_TOKENIZE
    assert all("answer_mask" not in ShardManager._tokenize(me, f) for f in formatted[:50])


def test_tag_tokenizer_build_is_unchanged():
    tokenizer, formatter = _tag_tokenizer()
    assert formatter.record_format is None and formatter.format_mode == "structured"
    assert len(tokenizer) == 49152 + 17
    assert tokenizer.pad_token == "<|pad|>"
    assert tokenizer.eos_token == "<|endoftext|>" and tokenizer.eos_token_id == 0
    for token in ("<|S|>", "<|/S|>", "<|A|>", "<|/A|>", "<|0|>", "<|9|>", "<|mask|>"):
        assert token in tokenizer.get_vocab()
    assert "<think>" not in tokenizer.get_vocab()


def _formatter_at_base_commit():
    try:
        source = subprocess.run(
            ["git", "show", f"{BASE_COMMIT}:src/olympiad_data/core/formatter.py"],
            cwd=REPO, capture_output=True, check=True, text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        pytest.skip(f"git history with {BASE_COMMIT} is not available here: {exc}")
    module = types.ModuleType(f"_formatter_{BASE_COMMIT}")
    module.__dict__["__name__"] = module.__name__
    sys.modules[module.__name__] = module
    try:
        exec(compile(source, f"{BASE_COMMIT}:formatter.py", "exec"), module.__dict__)
    finally:
        sys.modules.pop(module.__name__, None)
    return module.ProblemFormatter


def _view(formatter, spun) -> tuple:
    try:
        f = formatter.format(spun)
    except ValueError as exc:
        return ("ERR", str(exc))
    return (f.text, f.input_end_idx, f.scratch_start_idx, f.answer_start_idx)


def test_every_stage_formats_exactly_as_the_base_commit_formatter():
    import olympiad_data.generators  # noqa: F401
    from olympiad_data.datasets.sample_draw import draw_sample
    from olympiad_data.generators.registry import GeneratorRegistry
    from olympiad_data.language import create_spinner

    old = _formatter_at_base_commit()()
    new = ProblemFormatter()
    spinner = create_spinner(seed=0)
    compared = 0
    differing = []
    for stage in sorted({str(s) for s in GeneratorRegistry.list_stages()}):
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not names:
            continue
        generator = GeneratorRegistry.get(names[0])
        for seed in (1, 2):
            _, spun = draw_sample(generator, spinner, stage=stage, difficulty=1.0, sample_seed=seed)
            if _view(old, spun) != _view(new, spun):
                differing.append((stage, seed))
            compared += 1
    assert compared >= 2000, compared
    assert differing == []
