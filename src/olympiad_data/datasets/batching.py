"""Token-budget batching: sort a window of records by length, split by cost.

A fixed batch of B records costs ``B * T_max`` tokens of compute and memory,
where ``T_max`` is the longest record in the batch. One long record therefore
sets the cost of the whole batch. This module forms variable-size batches
instead, so that each batch obeys ``B * T_padded <= max_tokens``.

Algorithm (one planning window):

1. The sampler draws ``window_records`` records with its normal mixing, the
   same draws a fixed batch would make.
2. ``TokenBudgetPlan.cut`` sorts them by length and cuts the sorted run
   greedily into batches that fit the budget. If the last batch (the longest
   records) is under ``min_fill`` of the budget, its records are carried into
   the next window, once at most.
3. Each batch gets ``loss_scale = W_b / mean(W)``, where ``W_b`` is the
   batch's loss-normalizer mass (the denominator of the per-step weighted
   token mean) and the mean runs over the window's batches.
4. The batch order is shuffled with the batcher's own RNG, and the batches are
   emitted one per training step.

Why step 3 exists. The step loss is ``sum(w * CE) / W_b``. Sorting by length
makes ``W_b`` depend on length (a batch of short records carries more padding
and fewer real tokens), so without the scale the tokens of short records get
a larger share of the gradient: measured +20% for records under 100 tokens at
``length_quantum=1`` and more than +100% at 256. With the scale, the backward
loss is ``sum(w * CE) / mean(W)``, so the window's summed update is the
gradient of the window's global weighted token mean.

Contract (each point has a test in ``tests/datasets/test_batching.py``):

- Every drawn record is emitted exactly once (carried records one window
  later), so per-record mixing ratios are the sampler's ratios. The shuffle
  makes every batch of a window equally likely to come first, so a window cut
  short by a curriculum boundary does not favour short or long records.
- ``B * T_padded <= max_tokens`` for every emitted batch. A record whose
  padded length alone exceeds the budget raises; it is never dropped.
- Deterministic given the seed. ``state_dict`` carries the RNG, the pending
  batches and the carried records, so a resume continues the exact stream.
- Pure CPU. Nothing here touches a GPU tensor.

Padding stays right-side and labels stay ``-100`` on pad positions, so the
answer-token weights and the non-pad token counts are the same functions of
the records as with fixed batching.

Agent Note: .agents/notes/proposed/architecture/2026-09-26-dynamic-token-budget-batching.md
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

import torch

from olympiad_data.datasets.tool_variants import CHANNEL_TOOL, CHANNELS

__all__ = [
    "DynamicBatchingConfig",
    "PlannedBatch",
    "TokenBudgetPlan",
    "WindowedTokenBudgetBatcher",
    "collate_records",
    "round_up",
]

# Categories a record can carry, in the order SamplerBatch counts them.
_COUNTED_CATEGORIES = ("current", "review", "preview", "nlp", "auxiliary")


def round_up(length: int, quantum: int) -> int:
    """Smallest multiple of ``quantum`` that is >= ``length``."""
    return -(-int(length) // quantum) * quantum


@dataclass(frozen=True)
class DynamicBatchingConfig:
    """Settings for token-budget batching. ``enabled=False`` keeps fixed batches.

    Attributes:
        enabled: Use token-budget batches in training. Off by default.
        max_tokens: Upper bound on ``B * T_padded`` for every batch.
        window_records: Records drawn per planning window. Larger windows sort
            better (less padding) and hold more records in the checkpoint.
        length_quantum: ``T_padded`` is the batch max length rounded up to this
            multiple. Use the model's own pad multiple (MORPH pads to 256) so
            the budget measures what the model computes, or a value such as 64
            to bound the number of distinct tensor shapes under torch.compile.
        max_batch_size: Optional cap on records per batch.
        min_fill: The last batch of a window holds the longest records and can
            be nearly empty. If its cost is below ``min_fill * max_tokens`` its
            records are carried into the next window instead of trained as a
            tiny step, whose few tokens would each get a large share of that
            step's per-token mean loss. 0 disables the carry.
        batch_size_multiple: Round each batch's size down to a multiple of
            this value (the cut records start the next batch). A batch breaks
            the rule only when it is the last of its window, or when this many
            records of its length do not fit the budget. Bounds distinct shapes.
    """

    enabled: bool = False
    max_tokens: int = 32768
    window_records: int = 4096
    length_quantum: int = 1
    max_batch_size: Optional[int] = None
    batch_size_multiple: int = 1
    min_fill: float = 0.5

    def __post_init__(self) -> None:
        if int(self.max_tokens) < 1:
            raise ValueError(f"dynamic_batching.max_tokens must be >= 1, got {self.max_tokens}")
        if int(self.window_records) < 1:
            raise ValueError(
                f"dynamic_batching.window_records must be >= 1, got {self.window_records}"
            )
        if int(self.length_quantum) < 1:
            raise ValueError(
                f"dynamic_batching.length_quantum must be >= 1, got {self.length_quantum}"
            )
        if self.max_batch_size is not None and int(self.max_batch_size) < 1:
            raise ValueError(
                f"dynamic_batching.max_batch_size must be >= 1 or null, got {self.max_batch_size}"
            )
        if int(self.batch_size_multiple) < 1:
            raise ValueError(
                "dynamic_batching.batch_size_multiple must be >= 1, "
                f"got {self.batch_size_multiple}"
            )
        if not 0.0 <= float(self.min_fill) < 1.0:
            raise ValueError(f"dynamic_batching.min_fill must be in [0, 1), got {self.min_fill}")
        if self.max_batch_size is not None and int(self.max_batch_size) < int(self.batch_size_multiple):
            raise ValueError("dynamic_batching.max_batch_size must be >= batch_size_multiple")

    @classmethod
    def from_mapping(cls, raw: Optional[Mapping[str, Any]]) -> "DynamicBatchingConfig":
        """Build from a config mapping. ``None`` means the default (disabled).

        Unknown keys raise, so a misspelt option cannot be logged to wandb and
        then ignored at runtime.
        """
        if raw is None:
            return cls()
        if not isinstance(raw, Mapping):
            raise TypeError(f"dynamic_batching must be a mapping, got {type(raw).__name__}")
        known = {"enabled", "max_tokens", "window_records", "length_quantum",
                 "max_batch_size", "batch_size_multiple", "min_fill"}
        unknown = sorted(set(raw) - known)
        if unknown:
            raise ValueError(f"unknown dynamic_batching keys: {unknown}")
        max_batch = raw.get("max_batch_size")
        return cls(
            enabled=bool(raw.get("enabled", False)),
            max_tokens=int(raw.get("max_tokens", cls.max_tokens)),
            window_records=int(raw.get("window_records", cls.window_records)),
            length_quantum=int(raw.get("length_quantum", cls.length_quantum)),
            max_batch_size=None if max_batch is None else int(max_batch),
            batch_size_multiple=int(raw.get("batch_size_multiple", cls.batch_size_multiple)),
            min_fill=float(raw.get("min_fill", cls.min_fill)),
        )

    def as_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "max_tokens": self.max_tokens,
            "window_records": self.window_records,
            "length_quantum": self.length_quantum,
            "max_batch_size": self.max_batch_size,
            "batch_size_multiple": self.batch_size_multiple,
            "min_fill": self.min_fill,
        }


class TokenBudgetPlan:
    """Split one window of record lengths into budget-respecting batches."""

    def __init__(
        self,
        max_tokens: int,
        length_quantum: int = 1,
        max_batch_size: Optional[int] = None,
        batch_size_multiple: int = 1,
    ) -> None:
        self.max_tokens = int(max_tokens)
        self.length_quantum = int(length_quantum)
        self.max_batch_size = None if max_batch_size is None else int(max_batch_size)
        self.batch_size_multiple = int(batch_size_multiple)

    @classmethod
    def from_config(cls, config: DynamicBatchingConfig) -> "TokenBudgetPlan":
        return cls(
            max_tokens=config.max_tokens,
            length_quantum=config.length_quantum,
            max_batch_size=config.max_batch_size,
            batch_size_multiple=config.batch_size_multiple,
        )

    def padded_length(self, length: int) -> int:
        return round_up(length, self.length_quantum)

    def batch_cost(self, lengths: Sequence[int]) -> int:
        """Padded tokens of one batch: ``B * round_up(max(lengths))``."""
        return len(lengths) * self.padded_length(max(lengths))

    def split(self, lengths: Sequence[int], rng: random.Random) -> List[List[int]]:
        """``cut`` then shuffle the batch order with ``rng``."""
        batches = self.cut(lengths)
        rng.shuffle(batches)
        return batches

    def cut(self, lengths: Sequence[int]) -> List[List[int]]:
        """Batches as lists of indices into ``lengths``, shortest batch first.

        Sort ascending (ties by index, so the result is a pure function of the
        input) and cut greedily: a batch closes when one more record would push
        ``B * T_padded`` over the budget or B over ``max_batch_size``. Only the
        last batch (the longest records) can be far below the budget.
        """
        if not lengths:
            return []
        order = sorted(range(len(lengths)), key=lambda i: (int(lengths[i]), i))
        longest = int(lengths[order[-1]])
        if self.padded_length(longest) > self.max_tokens:
            raise ValueError(
                f"record of {longest} tokens (padded {self.padded_length(longest)}) "
                f"exceeds dynamic_batching.max_tokens={self.max_tokens}; raise the "
                "budget, records are never dropped"
            )
        cap = self.max_batch_size
        multiple = self.batch_size_multiple
        batches: List[List[int]] = []
        current: List[int] = []
        for index in order:
            # Sorted ascending, so the new record sets the batch's T.
            grown = len(current) + 1
            fits = grown * self.padded_length(lengths[index]) <= self.max_tokens
            if current and (not fits or (cap is not None and grown > cap)):
                keep = len(current) - len(current) % multiple if len(current) >= multiple else len(current)
                batches.append(current[:keep])
                current = current[keep:]
                # The carried records are shorter than `index`; re-check the
                # budget for the batch they now start, then add `index`.
                while current and (
                    (len(current) + 1) * self.padded_length(lengths[index]) > self.max_tokens
                    or (cap is not None and len(current) + 1 > cap)
                ):
                    batches.append(current)
                    current = []
            current.append(index)
        if current:
            batches.append(current)
        return batches


def collate_records(
    records: Sequence[Mapping[str, Any]],
    *,
    pad_token_id: int,
    length_quantum: int = 1,
    channel_aware: bool = False,
    answer_spans: bool = False,
) -> Dict[str, Any]:
    """Right-pad unpadded records into ``[B, T]`` tensors plus metadata lists.

    ``T`` is the longest record rounded up to ``length_quantum``. Pad positions
    get ``pad_token_id`` in ``input_ids``, 0 in ``attention_mask`` and -100 in
    ``labels``. Records must already be stripped of their shard padding.

    ``channel_aware`` (tool variants on): every record must carry ``channel``
    ("dsl" or "tool"); the result gains ``tool_rows`` (bool ``[B]``, True for
    a tool row) and ``tool_count``. Off, the result has neither key, exactly
    as before tool variants existed. No record is ever cut: ``T`` is the
    longest record, whatever its length.

    ``answer_spans`` (think_boxed record format): every record must carry
    ``answer_mask`` (bool, the tokens of its boxed answer content; all False
    for a record without an answer, such as an NLP row); the result gains
    ``answer_mask`` (bool ``[B, T]``, False on padding). Off, no such key.
    """
    if not records:
        raise ValueError("collate_records needs at least one record")
    lengths = [int(record["input_ids"].shape[0]) for record in records]
    width = round_up(max(lengths), length_quantum)
    batch = len(records)
    input_ids = torch.full((batch, width), int(pad_token_id), dtype=torch.long)
    attention_mask = torch.zeros((batch, width), dtype=torch.long)
    labels = torch.full((batch, width), -100, dtype=torch.long)
    counts = {category: 0 for category in _COUNTED_CATEGORIES}
    stages: List[Any] = []
    problem_types: List[str] = []
    source_names: List[str] = []
    source_roles: List[str] = []
    answer_mask = torch.zeros((batch, width), dtype=torch.bool) if answer_spans else None
    for row, (record, length) in enumerate(zip(records, lengths)):
        input_ids[row, :length] = record["input_ids"]
        attention_mask[row, :length] = record["attention_mask"]
        labels[row, :length] = record["labels"]
        if answer_mask is not None:
            mask = record.get("answer_mask")
            if mask is None or int(mask.shape[0]) != length:
                raise ValueError(
                    f"record {row} (stage {record.get('stage')!r}) has "
                    f"{'no answer_mask' if mask is None else f'an answer_mask of {int(mask.shape[0])} for {length} ids'}; "
                    "every record needs one under the think_boxed record format"
                )
            answer_mask[row, :length] = mask
        category = record["category"]
        if category not in counts:
            raise ValueError(f"record has unknown category {category!r}")
        counts[category] += 1
        stages.append(record["stage"])
        problem_types.append(record["problem_type"])
        source_names.append(record["source_name"])
        source_roles.append(record["source_role"])
    extra: Dict[str, Any] = {}
    if channel_aware:
        channels = [record.get("channel") for record in records]
        unknown = sorted({str(c) for c in channels if c not in CHANNELS})
        if unknown:
            raise ValueError(f"records carry unknown channel(s) {unknown}; expected {CHANNELS}")
        tool_rows = torch.tensor([c == CHANNEL_TOOL for c in channels], dtype=torch.bool)
        extra = {"tool_rows": tool_rows, "tool_count": int(tool_rows.sum())}
    if answer_mask is not None:
        extra["answer_mask"] = answer_mask
    return {
        **extra,
        "input_ids": input_ids,
        "attention_mask": attention_mask,
        "labels": labels,
        "stages": stages,
        "problem_types": problem_types,
        "source_names": source_names,
        "source_roles": source_roles,
        "current_count": counts["current"],
        "review_count": counts["review"],
        "preview_count": counts["preview"],
        "nlp_count": counts["nlp"],
        "auxiliary_count": counts["auxiliary"],
    }


@dataclass(frozen=True)
class PlannedBatch:
    """One emitted batch: unpadded records and the backward loss scale."""

    records: List[Dict[str, Any]]
    loss_scale: float


class WindowedTokenBudgetBatcher:
    """Hold one planning window of batches and emit them one at a time.

    The window is tagged with the stage it was drawn for. If the stage changes
    (graduation, regression, rollback), the rest of the window and any carried
    records are discarded before the next batch, so no record drawn for an old
    stage trains after the boundary. The shuffle makes the discarded batches a
    length-neutral sample of the window. The carried records (see
    ``DynamicBatchingConfig.min_fill``) are the one length-biased part: at most
    one underfull batch of the longest records per boundary.

    ``loss_mass_fn(labels_1d) -> float`` returns one record's share of the step
    loss denominator (``TeacherForcingTrainer.loss_mass_fn``). It must be set
    before the first window is planned; planning without it raises. A tool
    row (``record["channel"] == "tool"``) is weighed with
    ``loss_mass_fn(labels_1d, tool=True)``, because its answer tokens carry
    weight 1.0 instead of ``answer_weight`` (Spec 02 §7.2). A record with an
    ``answer_mask`` (think_boxed format) passes it as ``answer_mask=``: its
    answer span comes from the mask, not from tag ids.

    Long records pass whole: a record is never cut, and one whose padded
    length exceeds ``max_tokens`` raises in ``TokenBudgetPlan.cut``. A tool
    row longer than 512 tokens therefore trains in a batch of its own length
    class, as long as the budget holds it.
    """

    STATE_VERSION = 1

    def __init__(
        self,
        config: DynamicBatchingConfig,
        *,
        seed: Optional[int],
        loss_mass_fn: Optional[Callable[[torch.Tensor], float]] = None,
    ) -> None:
        if not config.enabled:
            raise ValueError("WindowedTokenBudgetBatcher needs dynamic_batching.enabled=true")
        self.config = config
        self.plan = TokenBudgetPlan.from_config(config)
        self.loss_mass_fn = loss_mass_fn
        # A string seed hashes deterministically (random.seed version 2), and a
        # separate stream keeps the sampler's own draws identical to fixed mode.
        self._rng = random.Random(f"token-budget-batcher:{seed}")
        self._pending: List[PlannedBatch] = []
        self._carry: List[Dict[str, Any]] = []
        self._window_stage: Optional[str] = None
        self.windows_drawn = 0
        self.records_drawn = 0
        self.records_discarded = 0

    @property
    def pending_batches(self) -> int:
        return len(self._pending)

    @property
    def carried_records(self) -> int:
        return len(self._carry)

    def next_batch(
        self,
        stage_key: str,
        draw: Callable[[int], List[Dict[str, Any]]],
    ) -> PlannedBatch:
        """The next batch. ``draw(n)`` returns n unpadded records."""
        if self._window_stage != stage_key and (self._pending or self._carry):
            self.records_discarded += len(self._carry) + sum(
                len(batch.records) for batch in self._pending
            )
            self._pending = []
            self._carry = []
        if not self._pending:
            self._plan_window(stage_key, draw)
        return self._pending.pop()

    def _record_mass(self, record: Dict[str, Any]) -> float:
        mass = record.get("loss_mass")
        if mass is None:
            if self.loss_mass_fn is None:
                raise RuntimeError(
                    "token-budget batcher has no loss_mass_fn; call "
                    "CurriculumSampler.set_loss_mass_fn(trainer.loss_mass_fn()) "
                    "before the first training batch"
                )
            spans = {} if "answer_mask" not in record else {"answer_mask": record["answer_mask"]}
            if record.get("channel") == CHANNEL_TOOL:
                mass = float(self.loss_mass_fn(record["labels"], tool=True, **spans))
            else:
                mass = float(self.loss_mass_fn(record["labels"], **spans))
            record["loss_mass"] = mass
        return mass

    def _plan_window(self, stage_key: str, draw: Callable[[int], List[Dict[str, Any]]]) -> None:
        drawn = draw(self.config.window_records)
        if len(drawn) != self.config.window_records:
            raise RuntimeError(
                f"draw({self.config.window_records}) returned {len(drawn)} records"
            )
        records = self._carry + drawn
        # A record is carried at most once, so no record waits more than one
        # extra window (the very longest would otherwise ride along forever).
        carried_before = {id(record) for record in self._carry}
        self._carry = []
        self.windows_drawn += 1
        self.records_drawn += len(drawn)
        self._window_stage = stage_key
        lengths = [int(record["input_ids"].shape[0]) for record in records]
        batches = self.plan.cut(lengths)
        last = batches[-1]
        if (
            len(batches) > 1
            and not any(id(records[i]) in carried_before for i in last)
            and self.plan.batch_cost([lengths[i] for i in last])
            < self.config.min_fill * self.config.max_tokens
        ):
            self._carry = [records[i] for i in last]
            batches = batches[:-1]
        masses = [sum(self._record_mass(records[i]) for i in batch) for batch in batches]
        mean_mass = sum(masses) / len(masses)
        if mean_mass <= 0.0:
            raise RuntimeError(
                "every batch in the window has zero loss mass (no supervised "
                "targets); the loss would be undefined"
            )
        planned = [
            PlannedBatch(records=[records[i] for i in batch], loss_scale=mass / mean_mass)
            for batch, mass in zip(batches, masses)
        ]
        self._rng.shuffle(planned)
        # Stored reversed so emission is a cheap pop() from the end.
        planned.reverse()
        self._pending = planned

    def state_dict(self) -> Dict[str, Any]:
        """Snapshot for checkpoints. It shares the record dicts, whose tensors
        never change after the draw (planning only adds a cached
        ``loss_mass``, a pure function of the labels), so the snapshot costs
        O(pending records)."""
        return {
            "version": self.STATE_VERSION,
            "config": self.config.as_dict(),
            "rng_state": self._rng.getstate(),
            "window_stage": self._window_stage,
            "pending": [
                {"records": list(batch.records), "loss_scale": batch.loss_scale}
                for batch in self._pending
            ],
            "carry": list(self._carry),
            "windows_drawn": self.windows_drawn,
            "records_drawn": self.records_drawn,
            "records_discarded": self.records_discarded,
        }

    def load_state_dict(self, state: Mapping[str, Any]) -> None:
        version = int(state["version"])
        if version != self.STATE_VERSION:
            raise ValueError(f"unsupported batcher state version {version}")
        saved = DynamicBatchingConfig.from_mapping(state["config"])
        if saved != self.config:
            raise ValueError(
                "dynamic_batching config changed across resume: "
                f"checkpoint={saved.as_dict()} runtime={self.config.as_dict()}"
            )
        rng_state = state["rng_state"]
        # torch.load may hand back the inner state as a list; setstate needs tuples.
        self._rng.setstate((rng_state[0], tuple(rng_state[1]), rng_state[2]))
        self._window_stage = state["window_stage"]
        self._pending = [
            PlannedBatch(records=list(batch["records"]), loss_scale=float(batch["loss_scale"]))
            for batch in state["pending"]
        ]
        self._carry = list(state["carry"])
        self.windows_drawn = int(state["windows_drawn"])
        self.records_drawn = int(state["records_drawn"])
        self.records_discarded = int(state["records_discarded"])
