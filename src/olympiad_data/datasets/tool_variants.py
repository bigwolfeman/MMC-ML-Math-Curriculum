"""Tool-variant rows for training: the admitted pool, its config and checks.

Spec 02 §7.1.3: inside each stage's current-focus slice, a fraction
``tool_variant_fraction`` of the records are tool records drawn from that
stage's admitted pool. The admission job (``olympiad_data.tool_records``)
writes the pool offline:

    <pool>/manifest.json
    <pool>/admitted/<stage>.jsonl     one JSON row per record

Each row carries ``record``, the stored form, the exact text from the first
question byte to ``<|endoftext|>``:

    <question>\\n<|tool|>python\\n<body>\\n<|/tool|>\\n<|A|><guess><|/A|><|endoftext|>

and every Python row carries ``response``, the program's exact stdout with its
final newline removed (Spec 03 §3.1; admission computes it by running the
body). A Python row without ``response`` raises at load with its file and
line: a pool admitted before Spec 03 must be re-admitted, never rendered
without its response.

This module loads that pool and turns each row into a training record. A tool
row is tokenized as it is: no formatter, no spinner, no tier masking. Its
labels are ``-100`` over the question (the same rule as a DSL row, whose labels
start at ``<|S|>``) and supervise everything from the first ``<|tool|>``
through EOS. Every record the sampler emits while tool variants are on carries
``channel`` ("dsl" or "tool"); the answer weighter reads it (Spec §7.2: tool
rows get weight 1.0 on ``<|A|>`` content, never ``answer_weight``).

Nothing here truncates. A tool row keeps every token (Spec §6.5.6, §7.3); the
trainer checks the longest row against the model context and the token budget
at startup and refuses to start if either cannot hold it.

The sampler hook that mixes these rows in lives in
``CurriculumSampler.draw_records``; see ``datasets/CLAUDE.md``.

Think-boxed record format (``record_format``, core/record_format.py): the
admitted ``record`` bytes stay in the tag format admission writes; the pool
checks that the row's ``question``/``tool``/``body``/``guess`` fields rebuild
that record byte for byte, then renders the row in the Spec 03 §3.1 shape
from ``question``/``tool``/``body``/``response`` (``RecordFormat.render_tool``:
the call in the Qwen3-Coder XML-parameter notation, then
``<tool_response>\\n<response>\\n</tool_response><eos>``; strings from config).
The answer span is the response content (``RecordFormat.response_span``, the
one reader ``core.record_format.last_response_span``), found by character
offsets; each record carries an ``answer_mask``, and a mask whose tokens do
not cover exactly the response characters raises. A Lean row (Spec 03 R-1)
renders the same way with ``response`` = the kernel's output for its program
(empty when it checks without a message) and must carry ``answer_spans`` and
``answer_rule`` (admission's ``lean_answer_marks``): its answer mask is the
tokens of those spans of the program (the value inside the theorem
statement), read by ``core.record_format.lean_answer_spans``; every token
that overlaps a span is weighed, also one that takes in a character outside
it (S3-LQ). A Lean row without spans (a restated claim, an unpaired verdict)
has an empty mask and trains at weight 1. The pool never
runs a program: that the response IS the body's stdout or the kernel's output
is admission's check (``admission.judge_response``, ``judge_lean_response``).

Held-out rows (``holdout_modulus``): a row is held out when its split key
(``tool_records.pool_rules.row_split_key``) is a multiple of the modulus
(``is_heldout_row``). Admission writes ``split_key`` on every row: rows that
share a bare question, a program or a draw instance are one group with one key
(W-ADM, 2026-11-07), so no held-out question, program or instance is a training
row in any stage, and the Python and Lean rows of one question are held out
together. A pool admitted before W-ADM has no ``split_key``; its rows split by
the hash of their bare question. (Until W-ADM the split was ``seed % modulus``,
and 22.5% of held-out rows had their exact question in the stage's training
rows: one question is drawn at many seeds.) Training draws never see a held-out
row; the loss-graduation evaluation scores it (``heldout_rows``), and so does
the tool scorer at each evaluation window (``training/tool_eval.heldout_tool_eval_set``
reads ``ToolRow.response``, the admitted stdout). ``admitted_stage_split`` gives
the schedule composer (curriculum/phase_compose.py) the seeds of each side per
stage, by the same rule.

Weight (W-ADM): a Lean row whose ``weight_spans``/``weight_rule`` a pool rule
wrote (``tool_records.pool_rules.WEIGHT_RULES``) is weighed on ``weight_spans``;
its ``answer_spans`` stay the places the tool scorer and the RL reader read.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import torch

from olympiad_data.tool_records import pool_rules as PR

from olympiad_data.core.record_format import (
    LEAN_ANSWER_RULES,
    TOOLS,
    AnswerSpanError,
    RecordFormat,
    render_tool_record,
    token_answer_mask,
    token_answer_mask_spans,
)

__all__ = [
    "CHANNEL_DSL",
    "CHANNEL_TOOL",
    "CHANNELS",
    "MISSING_STAGE_POLICIES",
    "RECORD_EOS",
    "TOOL_CLOSE",
    "TOOL_OPEN",
    "TOOL_SOURCE_NAME",
    "ToolRecordPool",
    "ToolRow",
    "ToolVariantConfig",
    "admitted_stage_seeds",
    "admitted_stage_split",
    "is_heldout_row",
    "require_record_tool_tokens",
    "require_tool_tokens",
    "tool_fraction",
]

TOOL_OPEN = "<|tool|>"
TOOL_CLOSE = "<|/tool|>"
RECORD_EOS = "<|endoftext|>"
ANSWER_OPEN = "<|A|>"
ANSWER_CLOSE = "<|/A|>"

CHANNEL_DSL = "dsl"
CHANNEL_TOOL = "tool"
CHANNELS = (CHANNEL_DSL, CHANNEL_TOOL)

# The source name tool rows carry in batch metadata. TokenBudgetState keys its
# per-source counters by "<role>/<name>", so the realized tool share of the
# current slice shows up as "current/olympiad_tool" beside "current/olympiad".
TOOL_SOURCE_NAME = "olympiad_tool"

# What the sampler does when a stage it trains has no admitted rows:
#   error  - raise when the stage is first drawn (default). A config that asks
#            for 0.2 never trains a stage at 0 without the operator knowing.
#   report - train that stage on DSL rows only, log a warning once per stage
#            and count the missed tool slots in sampler.get_stats() and the
#            sampler state. For runs whose pool covers only some bands.
MISSING_STAGE_POLICIES = ("error", "report")


def is_heldout_row(row: Mapping[str, Any], holdout_modulus: Optional[int]) -> bool:
    """True when an admitted row is held out of training: its split key
    (``pool_rules.row_split_key``) is a multiple of ``holdout_modulus``."""
    return PR.heldout_key(PR.row_split_key(row), holdout_modulus)


def admitted_stage_split(
    pool_dir: str | Path, holdout_modulus: Optional[int]
) -> Tuple[Dict[str, List[int]], Dict[str, List[int]]]:
    """(training seeds, held-out seeds) per stage, read without tokenizing:
    the sorted seeds of the stage's rows on each side of ``is_heldout_row``
    (one seed can be on both sides: its lanes draw different questions).
    Every stage with rows is in both maps; a side with no row is ``[]``.
    The schedule composer's split (curriculum/phase_compose.py ``_pool_seeds``);
    raises like ``admitted_stage_seeds``."""
    train: Dict[str, List[int]] = {}
    heldout: Dict[str, List[int]] = {}
    for stage, rows in _admitted_rows(pool_dir).items():
        sides: Tuple[set, set] = (set(), set())
        for row in rows:
            sides[is_heldout_row(row, holdout_modulus)].add(int(row["seed"]))
        train[stage], heldout[stage] = sorted(sides[0]), sorted(sides[1])
    return train, heldout


def admitted_stage_seeds(pool_dir: str | Path) -> Dict[str, List[int]]:
    """stage -> sorted admission seeds of its rows, read without tokenizing.

    For the schedule composer: which stages have tool rows and which seeds
    they cover. Raises like ``ToolRecordPool`` on a missing manifest or
    ``admitted/`` directory and on a row whose ``stage`` disagrees with its
    file. A stage file with no rows is left out.
    """
    return {stage: sorted({int(row["seed"]) for row in rows}) for stage, rows in _admitted_rows(pool_dir).items()}


def _admitted_rows(pool_dir: str | Path) -> Dict[str, List[Dict[str, Any]]]:
    """stage -> its admitted rows (parsed JSON), stages with no row left out."""
    root = Path(pool_dir)
    if not (root / "manifest.json").is_file():
        raise FileNotFoundError(
            f"tool pool {root} has no manifest.json; build it with "
            "`python -m olympiad_data.tool_records.admission admit --out {root}`"
        )
    admitted = root / "admitted"
    if not admitted.is_dir():
        raise FileNotFoundError(f"tool pool {root} has no admitted/ directory")
    result: Dict[str, List[Dict[str, Any]]] = {}
    for path in sorted(admitted.glob("*.jsonl")):
        rows = []
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}:{line_no}: not a JSON row ({error})") from error
            if str(row.get("stage")) != path.stem:
                raise ValueError(f"{path}:{line_no}: row stage {row.get('stage')!r} is in file {path.stem}.jsonl")
            rows.append(row)
        if rows:
            result[path.stem] = rows
    return result


def tool_fraction(value: float) -> Fraction:
    """The configured fraction as an exact rational (0.2 -> 1/5).

    The sampler's quota uses exact arithmetic, so the DSL share of a stage is
    never below ``1 - fraction`` at any point, not only on average.
    """
    return Fraction(str(float(value)))


@dataclass(frozen=True)
class ToolVariantConfig:
    """Trainer config for tool variants. ``fraction == 0`` (default) is off.

    Flat trainer keys (legacy YAML and the Hydra flattening use the same
    names): ``tool_variant_fraction``, ``tool_pool_dir``,
    ``tool_variant_missing_stage``.
    """

    fraction: float = 0.0
    pool_dir: Optional[str] = None
    missing_stage: str = "error"
    # Rows whose admission seed is a multiple of this are held out (None: no
    # held-out rows).
    holdout_modulus: Optional[int] = None
    # True when the run config sets a tool fraction per stage (StageMix): the
    # pool is then needed even though the run-level fraction is 0.
    per_stage: bool = False

    def __post_init__(self) -> None:
        fraction = float(self.fraction)
        if not 0.0 <= fraction < 1.0:
            raise ValueError(
                f"tool_variant_fraction must be in [0, 1), got {self.fraction}; "
                "1.0 would leave no DSL rows in the current slice"
            )
        if (fraction > 0.0 or self.per_stage) and not self.pool_dir:
            raise ValueError(
                f"tool_variant_fraction={fraction} (per_stage={self.per_stage}) needs "
                "tool_pool_dir (the admission output directory); there is no pool to draw from"
            )
        if fraction == 0.0 and not self.per_stage and self.pool_dir:
            raise ValueError(
                f"tool_pool_dir={self.pool_dir!r} is set but tool_variant_fraction=0; "
                "set a fraction or remove the pool dir (a declared pool that is "
                "never drawn from reads as configured behaviour)"
            )
        if self.holdout_modulus is not None and (
            isinstance(self.holdout_modulus, bool) or int(self.holdout_modulus) < 2
        ):
            raise ValueError(f"tool_holdout_modulus must be an int >= 2, got {self.holdout_modulus!r}")
        if self.missing_stage not in MISSING_STAGE_POLICIES:
            raise ValueError(
                f"tool_variant_missing_stage must be one of {MISSING_STAGE_POLICIES}, "
                f"got {self.missing_stage!r}"
            )

    @property
    def enabled(self) -> bool:
        return float(self.fraction) > 0.0 or bool(self.per_stage)

    @classmethod
    def from_flat_config(cls, config: Mapping[str, Any]) -> "ToolVariantConfig":
        pool_dir = config.get("tool_pool_dir")
        modulus = config.get("tool_holdout_modulus")
        return cls(
            fraction=float(config.get("tool_variant_fraction", 0.0) or 0.0),
            pool_dir=None if pool_dir in (None, "") else str(pool_dir),
            missing_stage=str(config.get("tool_variant_missing_stage", "error")),
            holdout_modulus=None if modulus is None else int(modulus),
            per_stage=bool(config.get("tool_variant_per_stage", False)),
        )

    def as_dict(self) -> Dict[str, Any]:
        return {
            "fraction": float(self.fraction),
            "pool_dir": self.pool_dir,
            "missing_stage": self.missing_stage,
            "holdout_modulus": self.holdout_modulus,
            "per_stage": bool(self.per_stage),
        }


def require_tool_tokens(tokenizer: Any) -> Dict[str, int]:
    """Ids of the tokens a tool record needs, or a ValueError naming the gap.

    Each of ``<|tool|>``, ``<|/tool|>``, ``<|A|>``, ``<|/A|>`` and
    ``<|endoftext|>`` must exist in the vocabulary and encode to exactly its
    own single id. The trainer's tokenizer today (StarCoder2 by default,
    SmolLM2 when ``tokenizer_base`` names it) has neither tool token, so tool
    variants cannot run on it: adding the tokens changes the vocabulary, and
    the model's embedding must be resized under Spec 02 §2.4 (identity gate,
    work package P-01). This function does not add tokens.
    """
    vocab = tokenizer.get_vocab()
    required = (TOOL_OPEN, TOOL_CLOSE, ANSWER_OPEN, ANSWER_CLOSE, RECORD_EOS)
    missing = [token for token in required if token not in vocab]
    if missing:
        raise ValueError(
            f"tool variants need the tokens {missing}, which the trainer tokenizer "
            f"({type(tokenizer).__name__}, vocab {len(vocab)}) does not define. "
            "Spec 02 §2.3-§2.4 (work package P-01): add <|tool|> and <|/tool|> as "
            "special tokens and resize the model embedding through the identity "
            "gate before enabling tool_variant_fraction. The trainer does not add "
            "them itself, because that would resize the embedding without the gate."
        )
    ids = {token: int(vocab[token]) for token in required}
    for token, token_id in ids.items():
        encoded = list(tokenizer.encode(token, add_special_tokens=False))
        if encoded != [token_id]:
            raise ValueError(
                f"{token!r} is in the vocabulary as id {token_id} but encodes to "
                f"{encoded}; it must be a special token that encodes to itself"
            )
    return ids


def require_record_tool_tokens(tokenizer: Any, fmt: RecordFormat) -> Dict[str, int]:
    """Ids of the tokens a think_boxed tool record needs, or a ValueError.

    ``fmt.tool_open``, ``fmt.tool_close`` and the EOS must each encode to
    exactly their own single id (``build_augmented_tokenizer`` with the same
    ``record_format`` adds them). The boxed answer is plain text.
    """
    vocab = tokenizer.get_vocab()
    required = (fmt.tool_open, fmt.tool_close, fmt.eos_token)
    missing = [token for token in required if token not in vocab]
    if missing:
        raise ValueError(
            f"the think_boxed tool records need {missing} in the trainer tokenizer "
            f"({type(tokenizer).__name__}, vocab {len(vocab)}); build it with "
            "build_augmented_tokenizer(record_format=...)"
        )
    ids = {token: int(vocab[token]) for token in required}
    for token, token_id in ids.items():
        encoded = list(tokenizer.encode(token, add_special_tokens=False))
        if encoded != [token_id]:
            raise ValueError(f"{token!r} encodes to {encoded}, not to its single id {token_id}")
    return ids


def legacy_tool_record(question: str, tool: str, body: str, guess: str) -> str:
    """The admitted record bytes (tag format, STYLE.md §2) of these fields."""
    return render_tool_record(
        question, tool, body, guess,
        tool_open=TOOL_OPEN, tool_close=TOOL_CLOSE,
        answer_open=ANSWER_OPEN, answer_close=ANSWER_CLOSE, eos=RECORD_EOS,
    )


@dataclass(frozen=True)
class ToolRow:
    """One admitted tool record, tokenized once at pool load.

    ``input_ids`` is shared by every draw of the row and is never written to;
    ``make_record`` builds a fresh labels tensor per draw.
    """

    input_ids: torch.Tensor
    label_start: int
    stage: str
    lane: str
    seed: int
    tool: str
    # bool [T], the answer tokens (think_boxed format only): the response
    # content of a Python row, the marked spans of a Lean row's program.
    answer_mask: Optional[torch.Tensor] = None
    # The admitted ``response``: a Python row's stdout, a Lean row's kernel
    # output (final newline removed). Training never reads it: the tool scorer
    # (training/tool_eval.py) compares generations with it.
    response: Optional[str] = None
    # A Lean row's program and its answer spans (offsets into the program),
    # in the record format; the scorer reads the value at those places.
    body: Optional[str] = None
    answer_spans: Tuple[Tuple[int, int], ...] = ()
    # The row's held-out group key (``pool_rules.row_split_key``).
    split_key: str = ""

    @property
    def length(self) -> int:
        return int(self.input_ids.shape[0])


class ToolRecordPool:
    """The admitted tool rows of every stage, tokenized with the trainer tokenizer.

    Args:
        pool_dir: admission output directory (``manifest.json``, ``admitted/``).
        tokenizer: the tokenizer under the trainer's tier mask (the ShardManager
            tokenizer's ``get_base_tokenizer()``). Tier masking would replace
            program tokens with ``<|mask|>``, so it must not be applied here.
        eos_token_id: the id the DSL path appends as EOS. Every record must end
            in exactly that id, or DSL and tool rows would teach two EOS tokens.
        record_format: the bound think_boxed RecordFormat, or None (tag
            format, rows tokenized as admitted).
        holdout_modulus: rows whose split key is a multiple of this are held
            out (``is_heldout_row``): ``rows`` never returns them,
            ``heldout_rows`` does. None holds out nothing.

    Every row is checked at load; any violation raises with the file and line:
    ``channel == "tool"``, a known ``tool``, ``stage`` equal to the file stem,
    a ``response`` field on a Python row, the record starts with
    ``question + "\\n<|tool|>" + tool`` and ends with ``<|endoftext|>``. Tag
    format: the token count equals the admission ``tokens`` field (so the pool
    was admitted under this tokenizer), and the ids hold one
    ``<|A|>...<|/A|>`` span after the first ``<|tool|>``. Record format: the
    fields rebuild the stored record, the row renders in the Spec 03 §3.1
    shape, and its answer mask covers exactly the response characters.
    """

    def __init__(
        self,
        pool_dir: str | Path,
        tokenizer: Any,
        *,
        eos_token_id: int,
        record_format: Optional[RecordFormat] = None,
        holdout_modulus: Optional[int] = None,
    ) -> None:
        self.pool_dir = Path(pool_dir)
        self.record_format = record_format
        if holdout_modulus is not None and (isinstance(holdout_modulus, bool) or int(holdout_modulus) < 2):
            raise ValueError(f"holdout_modulus must be an int >= 2, got {holdout_modulus!r}")
        self.holdout_modulus = None if holdout_modulus is None else int(holdout_modulus)
        manifest_path = self.pool_dir / "manifest.json"
        admitted_dir = self.pool_dir / "admitted"
        if not manifest_path.is_file():
            raise FileNotFoundError(
                f"tool pool {self.pool_dir} has no manifest.json; point tool_pool_dir "
                "at an admission output directory"
            )
        if not admitted_dir.is_dir():
            raise FileNotFoundError(f"tool pool {self.pool_dir} has no admitted/ directory")
        files = sorted(admitted_dir.glob("*.jsonl"))
        if not files:
            raise FileNotFoundError(f"tool pool {admitted_dir} holds no <stage>.jsonl files")

        if record_format is None:
            self.token_ids = require_tool_tokens(tokenizer)
            self._eos, self._tool_open = RECORD_EOS, TOOL_OPEN
        else:
            self.token_ids = require_record_tool_tokens(tokenizer, record_format)
            self._eos, self._tool_open = record_format.eos_token, record_format.tool_open
        if int(eos_token_id) != self.token_ids[self._eos]:
            raise ValueError(
                f"records end with {self._eos} (id {self.token_ids[self._eos]}) but the "
                f"trainer's EOS id is {eos_token_id}; DSL and tool rows would end differently"
            )
        self.eos_token_id = int(eos_token_id)

        digest = hashlib.sha256()
        manifest_bytes = manifest_path.read_bytes()
        self.manifest: Dict[str, Any] = json.loads(manifest_bytes)
        digest.update(manifest_bytes)

        self._rows: Dict[str, Tuple[ToolRow, ...]] = {}
        self._heldout: Dict[str, Tuple[ToolRow, ...]] = {}
        for path in files:
            raw = path.read_bytes()
            digest.update(path.name.encode() + b"\0" + raw)
            rows = self._load_stage_file(path, raw.decode("utf-8"), tokenizer)
            train = tuple(r for r in rows if not PR.heldout_key(r.split_key, self.holdout_modulus))
            heldout = tuple(r for r in rows if PR.heldout_key(r.split_key, self.holdout_modulus))
            if train:
                self._rows[path.stem] = train
            if heldout:
                self._heldout[path.stem] = heldout
        if not self._rows:
            raise ValueError(f"tool pool {admitted_dir} holds no admitted training rows")
        # The split is part of the pool's identity: resuming with another
        # modulus would train on rows that were held out before.
        # A pool without a split keeps the fingerprint it always had.
        if self.holdout_modulus is not None:
            digest.update(f"holdout_modulus={self.holdout_modulus}".encode())
            # W-ADM: the split moved from the seed to the split key; a checkpoint
            # taken under the seed split must not resume on this one.
            digest.update(b"split=split_key")
        self.fingerprint = digest.hexdigest()[:16]
        self.max_tokens = max(
            row.length
            for table in (self._rows, self._heldout)
            for rows in table.values()
            for row in rows
        )
        self.total_rows = sum(len(rows) for rows in self._rows.values())
        self.total_heldout_rows = sum(len(rows) for rows in self._heldout.values())

    def _load_stage_file(self, path: Path, text: str, tokenizer: Any) -> Tuple[ToolRow, ...]:
        parsed: List[Dict[str, Any]] = []
        for line_no, line in enumerate(text.splitlines(), start=1):
            if not line.strip():
                continue
            where = f"{path}:{line_no}"
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"{where}: not a JSON row ({error})") from error
            self._check_row_fields(row, path.stem, where)
            parsed.append({"row": row, "where": where})
        if not parsed:
            return ()
        if self.record_format is not None:
            return self._record_format_rows(parsed, tokenizer)
        encoded = tokenizer(
            [item["row"]["record"] for item in parsed],
            add_special_tokens=True,
            return_tensors=None,
        )["input_ids"]
        rows = []
        for item, ids in zip(parsed, encoded, strict=True):
            rows.append(self._tool_row(item["row"], list(ids), item["where"]))
        return tuple(rows)

    def _record_format_rows(self, parsed: List[Dict[str, Any]], tokenizer: Any) -> Tuple[ToolRow, ...]:
        """Render admitted rows in the Spec 03 §3.1 shape and tokenize them."""
        fmt = self.record_format
        rendered = []
        for item in parsed:
            row, where = item["row"], item["where"]
            if row["tool"] == "lean":
                self._check_lean_fields(row, where)
            for key in ("body", "guess"):
                if key not in row:
                    raise ValueError(f"{where}: admitted row has no {key!r} field")
            if legacy_tool_record(row["question"], row["tool"], row["body"], row["guess"]) != row["record"]:
                raise ValueError(
                    f"{where}: question/tool/body/guess do not rebuild the admitted record "
                    "byte for byte; the row cannot be re-rendered in the record format"
                )
            # W-ADM: a weight rule's `weight_spans` set the mask; `answer_spans` stay on the ToolRow for the scorer
            spans = row.get("weight_spans", row["answer_spans"]) if row["tool"] == "lean" else None
            try:
                rendered.append(fmt.render_tool(row["question"], row["tool"], row["body"], row["response"], spans))
            except ValueError as error:
                raise ValueError(f"{where}: {error}") from error
        encoded = tokenizer(
            [r.text for r in rendered],
            add_special_tokens=True,
            return_tensors=None,
            return_offsets_mapping=True,
        )
        rows = []
        for item, record, ids, offsets in zip(
            parsed, rendered, encoded["input_ids"], encoded["offset_mapping"], strict=True
        ):
            rows.append(self._record_format_row(item["row"], record, list(ids), offsets, item["where"]))
        return tuple(rows)

    def _record_format_row(self, row: Mapping[str, Any], record: Any, ids: List[int], offsets: Any, where: str) -> ToolRow:
        if ids[-1] != self.eos_token_id:
            raise ValueError(f"{where}: last id {ids[-1]} is not EOS {self.eos_token_id}")
        tool_open = self.token_ids[self._tool_open]
        tool_close = self.token_ids[self.record_format.tool_close]
        if ids.count(tool_open) != 1 or ids.count(tool_close) != 1:
            raise ValueError(f"{where}: expected exactly one {self._tool_open} and one {self.record_format.tool_close}")
        label_start = ids.index(tool_open)
        if row["tool"] == "lean":
            return self._lean_record_format_row(row, record, ids, offsets, where, label_start, ids.index(tool_close))
        span = self.record_format.response_span(record.text)
        mask = token_answer_mask(offsets, span)
        inside = [i for i, flag in enumerate(mask) if flag]
        if not inside or inside[0] <= ids.index(tool_close):
            raise ValueError(f"{where}: the response covers no token after {self.record_format.tool_close}")
        covered = (offsets[inside[0]][0], offsets[inside[-1]][1])
        if covered != span or inside != list(range(inside[0], inside[-1] + 1)):
            raise ValueError(
                f"{where}: the answer tokens cover characters {covered}, not exactly the response "
                f"{span} ({record.text[span[0]:span[1]]!r}); a token straddles the response edge"
            )
        return ToolRow(
            input_ids=torch.tensor(ids, dtype=torch.long),
            label_start=label_start,
            stage=str(row["stage"]),
            lane=str(row["lane"]),
            seed=int(row["seed"]),
            tool=str(row["tool"]),
            answer_mask=torch.tensor(mask, dtype=torch.bool),
            response=row.get("response"),
            split_key=PR.row_split_key(row),
        )

    def _lean_record_format_row(self, row, record, ids, offsets, where, label_start, close_at) -> ToolRow:
        """A Lean row's ToolRow: the answer mask is the tokens of its spans
        (``token_answer_mask_spans``), all inside the call (after the first
        ``tool_open``, before ``tool_close``)."""
        try:
            mask = token_answer_mask_spans(offsets, record.answer_spans, record.text)
        except AnswerSpanError as error:
            raise ValueError(f"{where}: {error}") from error
        inside = [i for i, flag in enumerate(mask) if flag]
        if inside and not label_start < inside[0] <= inside[-1] < close_at:
            raise ValueError(f"{where}: the answer tokens {inside[0]}..{inside[-1]} are not inside the tool call")
        return ToolRow(
            input_ids=torch.tensor(ids, dtype=torch.long),
            label_start=label_start,
            stage=str(row["stage"]),
            lane=str(row["lane"]),
            seed=int(row["seed"]),
            tool="lean",
            answer_mask=torch.tensor(mask, dtype=torch.bool),
            response=row["response"],
            body=row["body"],
            answer_spans=tuple(tuple(s) for s in row["answer_spans"]),
            split_key=PR.row_split_key(row),
        )

    @staticmethod
    def _check_lean_fields(row: Mapping[str, Any], where: str) -> None:
        """A Lean row in the record format (Spec 03 R-1): ``response`` (the
        kernel's output), ``answer_spans`` and ``answer_rule``; a row admitted
        before R-1 has none of them and must be re-admitted."""
        if not isinstance(row.get("response"), str) or not isinstance(row.get("answer_spans"), list):
            raise ValueError(
                f"{where}: Lean row has no 'response' (the kernel output) or no 'answer_spans' "
                "(Spec 03 R-1); the pool was admitted before the ruling: re-admit it"
            )
        rule = row.get("answer_rule")
        if rule not in LEAN_ANSWER_RULES or LEAN_ANSWER_RULES[rule] != bool(row["answer_spans"]):
            raise ValueError(f"{where}: Lean row has answer_rule {rule!r} with {len(row['answer_spans'])} span(s)")
        if ("weight_spans" in row) != ("weight_rule" in row):
            raise ValueError(f"{where}: Lean row has one of weight_spans/weight_rule without the other")
        if "weight_spans" in row:
            names = str(row["weight_rule"]).split("+")
            if not names or any(n not in PR.WEIGHT_RULES for n in names):
                raise ValueError(f"{where}: unknown weight_rule {row['weight_rule']!r}; known: {PR.WEIGHT_RULES}")
            spans = row["weight_spans"]
            if not isinstance(spans, list) or not all(PR.inside(s, row["answer_spans"]) for s in spans):
                raise ValueError(f"{where}: weight_spans {spans!r} are not inside the answer spans "
                                 f"{row['answer_spans']!r}; a weight rule only removes weight")

    @staticmethod
    def _check_row_fields(row: Mapping[str, Any], stem: str, where: str) -> None:
        for key in ("record", "channel", "tool", "stage", "lane", "seed", "tokens", "question"):
            if key not in row:
                raise ValueError(f"{where}: admitted row has no {key!r} field")
        if row["channel"] != CHANNEL_TOOL:
            raise ValueError(f"{where}: channel is {row['channel']!r}, expected 'tool'")
        if row["tool"] not in TOOLS:
            raise ValueError(f"{where}: unknown tool {row['tool']!r}")
        if row["tool"] == "python" and not isinstance(row.get("response"), str):
            raise ValueError(
                f"{where}: Python row has no 'response' field (the program's stdout, Spec 03 "
                "§3.1); the pool was admitted before Spec 03: re-admit it"
            )
        if str(row["stage"]) != stem:
            raise ValueError(f"{where}: row stage {row['stage']!r} is in file {stem}.jsonl")
        record = row["record"]
        prefix = f"{row['question']}\n{TOOL_OPEN}{row['tool']}\n"
        if not record.startswith(prefix):
            raise ValueError(f"{where}: record does not start with its question and {TOOL_OPEN}{row['tool']}")
        if not record.endswith(RECORD_EOS):
            raise ValueError(f"{where}: record does not end with {RECORD_EOS}")

    def _tool_row(self, row: Mapping[str, Any], ids: List[int], where: str) -> ToolRow:
        if len(ids) != int(row["tokens"]):
            raise ValueError(
                f"{where}: {len(ids)} tokens under the trainer tokenizer, admission "
                f"counted {row['tokens']}; the pool was admitted under a different "
                "tokenizer (Spec 02 §6.5.6 counts with the frozen tokenizer)"
            )
        if ids[-1] != self.eos_token_id:
            raise ValueError(f"{where}: last id {ids[-1]} is not EOS {self.eos_token_id}")
        tool_open = self.token_ids[TOOL_OPEN]
        try:
            label_start = ids.index(tool_open)
        except ValueError:
            raise ValueError(f"{where}: no {TOOL_OPEN} token after tokenization") from None
        tail = ids[label_start:]
        if tail.count(self.token_ids[ANSWER_OPEN]) != 1 or tail.count(self.token_ids[ANSWER_CLOSE]) != 1:
            raise ValueError(f"{where}: expected exactly one {ANSWER_OPEN}...{ANSWER_CLOSE} span")
        if tail.index(self.token_ids[ANSWER_OPEN]) > tail.index(self.token_ids[ANSWER_CLOSE]):
            raise ValueError(f"{where}: {ANSWER_CLOSE} precedes {ANSWER_OPEN}")
        return ToolRow(
            input_ids=torch.tensor(ids, dtype=torch.long),
            label_start=label_start,
            stage=str(row["stage"]),
            lane=str(row["lane"]),
            seed=int(row["seed"]),
            tool=str(row["tool"]),
            response=row.get("response"),
            split_key=PR.row_split_key(row),
        )

    def stages(self) -> List[str]:
        """Stages with training rows."""
        return sorted(self._rows)

    def has_stage(self, stage: Any) -> bool:
        """True when the stage has training rows."""
        return str(stage) in self._rows

    def rows(self, stage: Any) -> Sequence[ToolRow]:
        """The stage's training rows (held-out rows excluded)."""
        return self._rows[str(stage)]

    def has_heldout(self, stage: Any) -> bool:
        return str(stage) in self._heldout

    def heldout_rows(self, stage: Any) -> Sequence[ToolRow]:
        """The stage's held-out rows (``is_heldout_row``)."""
        return self._heldout[str(stage)]

    def make_record(self, row: ToolRow, *, stage: Any, category: str) -> Dict[str, Any]:
        """A sampler record for ``row``: same keys as a shard record, plus ``channel``."""
        labels = row.input_ids.clone()
        labels[: row.label_start] = -100
        extra = {} if row.answer_mask is None else {"answer_mask": row.answer_mask}
        return {
            **extra,
            "input_ids": row.input_ids,
            "attention_mask": torch.ones(row.length, dtype=torch.long),
            "labels": labels,
            "stage": stage,
            "problem_type": row.lane,
            "category": category,
            "source_name": TOOL_SOURCE_NAME,
            "source_role": category,
            "channel": CHANNEL_TOOL,
        }
