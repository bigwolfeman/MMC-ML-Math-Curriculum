"""Shared fakes and digests for tests/datasets/test_tool_variants.py.

Not collected by pytest (leading underscore). The fraction-0 golden digests in
the test file were produced by these functions on the data path as it was
before tool variants existed (commit d231276), so the helpers here must not
change the way they draw or hash: a change would silently re-baseline the
"byte-identical to before" test.
"""
from __future__ import annotations

import hashlib
import random
from typing import Any, List

import torch

from olympiad_data.datasets.batching import DynamicBatchingConfig
from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig
from olympiad_data.training.answer_weighter import AnswerTokenWeighter

A_START, A_END = 1000, 1001


class FakeTokenizer:
    """Only what AnswerTokenWeighter reads."""

    def get_vocab(self):
        return {"<|A|>": A_START, "<|/A|>": A_END}


class FakeShardManager:
    """Deterministic stand-in for ShardManager.

    Stage ``a.b`` emits right-padded rows of length about ``8 * (b + 1)``, each
    with one ``<|A|>`` span, labels masked over the first third. The RNG state
    round-trips through ``state_dict``.
    """

    pad_token_id = 0

    def __init__(self, seed: int = 0):
        self.rng = random.Random(seed)
        self.uid = 0

    def ensure_stages(self, stages, difficulty):
        return None

    def warmup(self, stages, difficulty, priority_stages=None):
        return None

    def get_batch(self, stage, count):
        k = int(str(stage).split(".")[-1]) if "." in str(stage) else 1
        width = 16 * (k + 1) + 8
        ids = torch.zeros(count, width, dtype=torch.long)
        mask = torch.zeros_like(ids)
        labels = torch.full_like(ids, -100)
        for row in range(count):
            n = self.rng.randint(max(8, 4 * (k + 1)), min(width, 12 * (k + 1)))
            self.uid += 1
            ids[row, :n] = torch.arange(n) % 900 + 1 + (self.uid % 50)
            ids[row, n - 4] = A_START
            ids[row, n - 2] = A_END
            mask[row, :n] = 1
            labels[row, n // 3:n] = ids[row, n // 3:n]
        return {"input_ids": ids, "attention_mask": mask, "labels": labels,
                "problem_types": [f"lane_{stage}"] * count}

    def state_dict(self):
        return {"rng": self.rng.getstate(), "uid": self.uid}

    def load_state_dict(self, state, hot_stages=None):
        r = state["rng"]
        self.rng.setstate((r[0], tuple(r[1]), r[2]))
        self.uid = int(state["uid"])
        return {}

    def restore_live_state(self, state):
        return self.load_state_dict(state)


def count_mass(labels: torch.Tensor) -> float:
    return float((labels[1:] != -100).sum().item())


def default_sampler_config(dynamic: bool = False, **overrides: Any) -> SamplerConfig:
    kwargs = dict(
        adaptive_weights=False,
        disable_preview=False,
        current_weight=0.6,
        review_weight=0.25,
        preview_weight=0.15,
        dynamic_batching=(
            DynamicBatchingConfig(enabled=True, max_tokens=2048, window_records=256)
            if dynamic else DynamicBatchingConfig()
        ),
    )
    kwargs.update(overrides)
    return SamplerConfig(**kwargs)


def make_sampler(config: SamplerConfig, seed: int = 7, stage: str = "3.9") -> CurriculumSampler:
    sampler = CurriculumSampler(FakeShardManager(seed=seed), current_stage=stage,
                                config=config, seed=seed)
    if config.dynamic_batching.enabled:
        sampler.set_loss_mass_fn(count_mass)
    return sampler


def _hash_tensor(h, tensor: torch.Tensor) -> None:
    h.update(repr((tuple(tensor.shape), str(tensor.dtype))).encode())
    h.update(tensor.contiguous().numpy().tobytes())


def batch_digest(batches: List[Any], sampler: CurriculumSampler) -> str:
    h = hashlib.sha256()
    for b in batches:
        for tensor in (b.input_ids, b.attention_mask, b.labels):
            _hash_tensor(h, tensor)
        h.update(repr((
            [str(s) for s in b.stages], list(b.problem_types),
            b.current_count, b.review_count, b.preview_count, b.nlp_count,
            b.auxiliary_count, list(b.source_names), list(b.source_roles),
            b.loss_scale,
        )).encode())
    h.update(repr(sampler._rng.getstate()).encode())
    h.update(repr(sorted(sampler.state_dict())).encode())
    return h.hexdigest()


def fixed_stream_digest(config: SamplerConfig) -> str:
    sampler = make_sampler(config)
    batches = [sampler.get_batch(32) for _ in range(25)]
    batches += [sampler.next_training_batch(32) for _ in range(5)]
    return batch_digest(batches, sampler)


def dynamic_stream_digest(config: SamplerConfig) -> str:
    sampler = make_sampler(config)
    batches = [sampler.next_training_batch(32) for _ in range(40)]
    return batch_digest(batches, sampler)


def weighter_digest() -> str:
    """Weights and stats of the default (channel-free) weighter call."""
    g = torch.Generator().manual_seed(11)
    labels = torch.randint(1, 900, (6, 40), generator=g)
    labels[:, :5] = -100
    labels[:, 30:] = -100
    for row in range(6):
        labels[row, 10 + row] = A_START
        labels[row, 14 + row] = A_END
    labels[5, 20] = A_START  # an unclosed second span
    h = hashlib.sha256()
    for aw in (15.0, 10.0, 5.0, 2.5):
        weighter = AnswerTokenWeighter(FakeTokenizer(), answer_weight=aw)
        weights = weighter.get_weights_for_batch(None, labels)
        _hash_tensor(h, weights)
        h.update(repr(sorted(weighter.get_answer_token_stats(labels, weights=weights).items())).encode())
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Tool-variant helpers (added with the tool-variant change; the digests above
# do not use them).
# ---------------------------------------------------------------------------

import contextlib  # noqa: E402
import functools  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
from pathlib import Path  # noqa: E402

REAL_POOL = Path(__file__).resolve().parent / "fixtures" / "tool_pool_real"
SMOLLM2 = "HuggingFaceTB/SmolLM2-135M"
TOOL_TOKENS = ["<|tool|>", "<|/tool|>"]


@functools.lru_cache(maxsize=None)
def tool_tokenizer():
    """SmolLM2 + formatter tokens + the two tool tokens: the admission tokenizer
    (tool_records/draw.py builds it the same way)."""
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, _ = build_augmented_tokenizer(tokenizer_name=SMOLLM2)
    tokenizer.add_special_tokens({"additional_special_tokens": TOOL_TOKENS},
                                 replace_additional_special_tokens=False)
    return tokenizer


@functools.lru_cache(maxsize=None)
def plain_tokenizer(name: str):
    """The trainer tokenizer as built today: base + formatter tokens, no tool tokens."""
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, _ = build_augmented_tokenizer(tokenizer_name=name)
    return tokenizer


def real_rows(stage: str) -> list:
    path = REAL_POOL / "admitted" / f"{stage}.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def long_python_row(stage: str = "2.3", terms: int = 400) -> dict:
    """A synthetic admitted row whose record is far over 512 tokens."""
    question = "Solve this in Python. Add the listed numbers."
    body = "xs = [" + ", ".join(str(1000 + i) for i in range(terms)) + "]\nprint(sum(xs))"
    guess = str(sum(1000 + i for i in range(terms)))
    record = f"{question}\n<|tool|>python\n{body}\n<|/tool|>\n<|A|>{guess}<|/A|><|endoftext|>"
    tokens = len(tool_tokenizer()(record, add_special_tokens=False)["input_ids"])
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        exec(body, {})  # the body's real stdout, as admission runs it (a plain sum: no sandbox needed)
    return {"record": record, "channel": "tool", "tool": "python", "stage": stage,
            "lane": "long_sum", "seed": 1, "tokens": tokens, "over_512": tokens > 512,
            "question": question, "guess": guess, "body": body, "response": stdout.getvalue()[:-1],
            "compiler_version": "test"}


def write_pool(root: Path, stages: dict) -> Path:
    """A pool directory with the real manifest and ``{stage: [rows]}``."""
    (root / "admitted").mkdir(parents=True)
    shutil.copy(REAL_POOL / "manifest.json", root / "manifest.json")
    for stage, rows in stages.items():
        (root / "admitted" / f"{stage}.jsonl").write_text(
            "".join(json.dumps(row) + "\n" for row in rows)
        )
    return root


def count_mass_any(labels: torch.Tensor, tool: bool = False) -> float:
    """count_mass with the channel keyword the batcher passes for tool rows."""
    return count_mass(labels)
