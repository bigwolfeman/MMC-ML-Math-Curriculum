"""The trained form of a tool record and its token count (Spec 03 T-210).

A Python tool record trains in the Spec 03 §3.1 shape
(`core.record_format.RecordFormat.render_tool(question, tool, body, response)`),
tokenized by the SmolLM2 run's tokenizer. That tokenizer comes from ONE
builder, `vocab.build_augmented_tokenizer`, which `train_olympiad` calls with
`data.tokenizer` and `data.record_format` (think_boxed: the base SmolLM2
tokenizer plus exactly the four record tokens `<think>`, `</think>`,
`<tool_call>`, `</tool_call>`). `trained_tokenizer` calls that builder with the
SmolLM2 run's arguments: the base named by the model config
(`configs/model/smollm2_135m.yaml` `hf_model_id`) and the think_boxed record
format. It adds nothing of its own.

`trained_counts` tokenizes exactly as the tool pool does
(`datasets.tool_variants.ToolRecordPool`: `add_special_tokens=True`, the
rendered text ends in the base EOS), so a count here is the length of the ids
the trainer feeds (tests/tool_records/test_trained_form.py compares them).

The stored tag form (`row["record"]`, `row["tokens"]`, `row["over_512"]`,
`draw.Drawer.count`, the family files' `tokens:` lines and lint L17/L91/L92)
is counted with the from-scratch augmented tokenizer plus `<|tool|>`/`<|/tool|>`.
It stays as it is until a band migrates (Phase 6); `trained_tokens` is the
count of what trains. A Lean row (ruling R-1) renders with its kernel response and answer spans.
"""
from __future__ import annotations

import functools
from pathlib import Path
from typing import Any, Iterable, List, Sequence, Tuple

from olympiad_data.core.record_format import MODE_THINK_BOXED, RecordFormat, RecordFormatConfig

REPO = Path(__file__).resolve().parents[3]
MODEL_CONFIG = REPO / "configs/model/smollm2_135m.yaml"
THINK_BOXED = RecordFormatConfig(mode=MODE_THINK_BOXED)


def model_tokenizer_name(path: Path = MODEL_CONFIG) -> str:
    """The base tokenizer of the SmolLM2 run: the model config's `hf_model_id`
    (the trainer's `data.tokenizer` must name the same model; the identity
    gate report binds the two)."""
    import yaml

    block = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    name = block.get("hf_model_id")
    if not name:
        raise ValueError(f"{path} names no hf_model_id")
    return str(name)


@functools.lru_cache(maxsize=None)
def model_context_limit(path: Path = MODEL_CONFIG) -> int:
    """The longest sequence the SmolLM2 run's model accepts: `max_position_embeddings` of the HF config of the
    model config's `hf_model_id` at its pinned `hf_revision`, from the local cache. It is the number the trainer
    checks the longest tool row against at startup (`hf_causal_lm` sets `max_seq_len` from it), so a row the pool
    refuses as `over_model_context` (`pool_rules`) is exactly a row the trainer would refuse to start with."""
    import json

    import yaml

    from models.hf_causal_lm.source_manifest import resolve_source

    block = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    source = resolve_source(str(block["hf_model_id"]), block.get("hf_revision"), require_pinned=True)
    config = json.loads((source.directory / "config.json").read_text(encoding="utf-8"))
    limit = config.get("max_position_embeddings")
    if not isinstance(limit, int) or limit <= 0:
        raise ValueError(f"{source.directory}/config.json has no positive max_position_embeddings ({limit!r})")
    return limit


@functools.lru_cache(maxsize=None)
def trained_tokenizer(tokenizer_name: str | None = None,
                      record_format: RecordFormatConfig = THINK_BOXED) -> Tuple[Any, RecordFormat]:
    """(tokenizer, bound RecordFormat) of the SmolLM2 think_boxed run, from
    `vocab.build_augmented_tokenizer` (the trainer's builder), local HF cache
    only. Cached per (name, record format)."""
    from olympiad_data.vocab import build_augmented_tokenizer

    if not record_format.enabled:
        raise ValueError(f"the trained form is the think_boxed record; record_format.mode is {record_format.mode!r}")
    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=tokenizer_name or model_tokenizer_name(),
        record_format=record_format,
        local_files_only=True,
    )
    return tokenizer, formatter.record_format


def trained_texts(fmt: RecordFormat, rows: Iterable) -> List[str]:
    """The §3.1 text of each (question, tool, body, response)."""
    return [fmt.render_tool(q, tool, body, response).text for q, tool, body, response in rows]


def trained_ids(tokenizer: Any, fmt: RecordFormat, rows: Sequence) -> List[List[int]]:
    """Token ids of each (question, tool, body, response) in the trained form,
    encoded as the tool pool encodes them (one batched call, special tokens
    on)."""
    texts = trained_texts(fmt, rows)
    if not texts:
        return []
    return [list(ids) for ids in tokenizer(texts, add_special_tokens=True, return_tensors=None)["input_ids"]]


def trained_counts(rows: Sequence, tokenizer: Any = None, fmt: RecordFormat | None = None) -> List[int]:
    """Token count of each (question, tool, body, response) in the trained
    form; the SmolLM2 run's tokenizer unless one is given (both or neither)."""
    if (tokenizer is None) != (fmt is None):
        raise ValueError("pass the tokenizer and its bound RecordFormat together, or neither")
    if tokenizer is None:
        tokenizer, fmt = trained_tokenizer()
    return [len(ids) for ids in trained_ids(tokenizer, fmt, rows)]
