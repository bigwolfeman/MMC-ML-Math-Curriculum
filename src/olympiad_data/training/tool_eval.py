"""Scoring of tool-record generations (Spec 03 §3.1, task T-207).

A tool record is the question, one call in the Qwen3-Coder XML-parameter
notation, and the tool's response (``core.record_format.RecordFormat.
render_tool``). A model prompted with the question writes the call AND its
guess of the response. The generated program runs in the admission sandbox
(``tool_records.pyexec.PyExecutor``, ``PYTHONHASHSEED=0``); its stdout, final
newline removed, is compared as text. Three scores per generation, with the
names and meanings of Spec 02 §8 (C-13):

* ``exec``: the program's real stdout equals the gold response. The program
  computes the right answer.
* ``pred``: the predicted response equals the program's real stdout. The model
  knows what its own program prints.
* ``answer``: the predicted response equals the gold response. The model's
  answer is right, whatever its program does.

The gold response is the pool row's ``response``, the real stdout of the
admitted program, so there is no normalization: the response is a print, and
the print is canonical by contract (STYLE L98). A program that exits non-zero,
writes to stderr or times out has no stdout and scores 0 on ``exec`` and
``pred``.

Both read the response through ``RecordFormat.parse_tool_record``, which reads
the answer span with ``core.record_format.last_response_span`` (the one
reader). A generation that does not parse scores 0 on both and is counted
malformed with its reason and its parse-failure code (Spec 02 §3.4, read in
the Spec 03 §3.1 shape; ``PARSE_FAIL_CODES``). A call to another tool than the
row's is ``wrong_tool``, never a stop of the run.

A Lean row (Spec 03 R-1, maintainer 2026-09-30) has a ``LeanGold``: its response is
what the kernel prints for its program (empty when it checks without a
message), and its answer is the value inside the theorem statement. The
generated program is kernel-checked on the 3070 (``LeanChecker``, the
admission runner ``tool_records.lean_batch``):

* ``exec``: the kernel accepts the generated program (``theorem t`` checks,
  axioms within the allowed set);
* ``pred``: the predicted response equals what the kernel printed for it
  (``lean_batch.lean_response``, the rule admission writes responses with);
* ``answer``: the generated program holds the gold value at the gold answer
  spans (``core.record_format.read_marked_values``: the gold lines outside the
  spans are fixed, the texts inside must equal the gold's, which admission
  wrote as the Lean literal of the DSL answer). A gold row without spans (a
  restated claim, an unpaired verdict, ``LEAN_ANSWER_RULES``) answers right
  when the generated theorem line equals the gold's.

A program that is not a record program (no ``import Mathlib`` first line, no
``theorem t`` line) is not sent to the kernel: exec 0, pred 0, no output.

At every evaluation window (Spec 02 §8.1, C-13; Spec 03 T-211) the trainer
scores held-out pool rows: ``heldout_tool_eval_set`` picks them and cuts each
row's prompt at the row's own label boundary (the ids training does not
supervise: the question and its newline), the trainer generates greedily from
those prompts, this scorer runs the programs, and ``tool_eval_metrics`` turns
the scores into the ``tool/...`` wandb keys, overall and per stage. The
numbers are logged, never read by graduation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import torch

from olympiad_data.core.record_format import (
    RecordFormat,
    ResponseSpanError,
    ToolCallParseError,
    lean_answer_spans,
    read_marked_values,
    response_of_stdout,
)

__all__ = [
    "LEAN_NO_KERNEL",
    "PARSE_FAIL_CODES",
    "LeanChecker",
    "LeanGold",
    "ToolEvalConfig",
    "ToolEvalItem",
    "ToolEvalSet",
    "ToolScore",
    "heldout_tool_eval_set",
    "score_tool_generations",
    "tool_eval_metrics",
]

# The reason a held-out Lean row is skipped instead of scored: the window was
# given no Lean checker (``heldout_tool_eval_set(..., lean=False)``, the
# trainer's window today), so nothing can kernel-check a generated program.
# Counted per stage, never scored as 0.
LEAN_NO_KERNEL = "lean_no_kernel"

# Why a generation could not be scored (Spec 02 §3.4, ``tool/parse_fail/<code>``,
# §8.1), for a Python question in the Spec 03 §3.1 record shape. The first
# code whose condition holds is the one counted, in this order:
#   channel_mismatch  the text has no ``<tool_call>``: the tool question got no
#                     tool call (a ``<think>`` trace, prose, a bare answer).
#   no_answer         no closed ``<tool_response>`` block: nothing to read as
#                     the answer (cut at the token cap, or EOS after the call).
#   malformed_call    a call and a closed response are there, but the text is
#                     not in the ``render_tool`` shape (function line,
#                     parameter line, unclosed program, text between the call
#                     and its response). Not in §3.4, whose one-line
#                     ``<|tool|>python`` header could not be malformed; the
#                     Qwen3-Coder XML call of §3.1 can.
#   wrong_tool        the call parsed and names a tool other than the row's
#                     (a Lean call on a Python row, a Python call on a Lean row).
#   special_in_body   the call parsed and its program holds a reserved record
#                     string (``RecordFormat.tool_reserved_strings``).
PARSE_FAIL_CODES = ("channel_mismatch", "no_answer", "malformed_call", "wrong_tool", "special_in_body")


@dataclass(frozen=True)
class ToolScore:
    """The scores of one generation. ``malformed`` says why a generation
    could not be scored, in words (None when it was scored); ``parse_fail``
    is the same failure as one of ``PARSE_FAIL_CODES``."""

    exec: float
    pred: float
    answer: float
    predicted: Optional[str]
    stdout: Optional[str]
    malformed: Optional[str]
    parse_fail: Optional[str] = None

    def __post_init__(self) -> None:
        if (self.malformed is None) != (self.parse_fail is None):
            raise ValueError(f"malformed {self.malformed!r} and parse_fail {self.parse_fail!r} must be set together")
        if self.parse_fail is not None and self.parse_fail not in PARSE_FAIL_CODES:
            raise ValueError(f"parse_fail {self.parse_fail!r} is not one of {PARSE_FAIL_CODES}")


@dataclass(frozen=True)
class _Unscored:
    """A generation that is not scored: its ``PARSE_FAIL_CODES`` code and why."""

    code: str
    reason: str


def _unparsed_code(text: str, fmt: RecordFormat) -> str:
    """The code of a text ``parse_tool_record`` refused (the first three
    conditions of ``PARSE_FAIL_CODES``)."""
    if fmt.config.tool_open not in text:
        return "channel_mismatch"
    try:
        span = fmt.response_span(text)
    except ResponseSpanError:
        return "no_answer"
    if span is None:
        return "no_answer"
    return "malformed_call"


@dataclass(frozen=True)
class LeanGold:
    """The gold of a Lean row: its admitted ``response`` (the kernel's output),
    its program and the answer spans of that program (offsets into ``body``)."""

    response: str
    body: str
    answer_spans: Tuple[Tuple[int, int], ...] = ()

    def __post_init__(self) -> None:
        lean_answer_spans(self.body, self.answer_spans)

    def answer_right(self, body: str) -> bool:
        """The generated program holds the gold value at the gold spans; with no
        spans, its theorem line is the gold's."""
        if self.answer_spans:
            values = read_marked_values(self.body, self.answer_spans, body)
            return values is not None and values == [self.body[s:e] for s, e in self.answer_spans]
        return _theorem_line(body) is not None and _theorem_line(body) == _theorem_line(self.body)


def _theorem_line(body: str) -> Optional[str]:
    return next((ln for ln in body.split("\n") if ln.startswith("theorem ")), None)


def _is_record_program(body: str) -> bool:
    """A Lean program the batch runner can check: ``import Mathlib`` first and
    a ``theorem t`` line (its verdict is read from ``#print axioms ….t``)."""
    lines = body.split("\n")
    return lines[0] == "import Mathlib" and any(ln.startswith(("theorem t ", "theorem t:")) for ln in lines)


class LeanChecker:
    """Kernel-checks generated Lean programs on the 3070 with the admission
    runner (``tool_records.lean_batch.run_batch``: one Lean process per batch,
    failures re-checked alone). ``check_many(bodies)`` returns, per body,
    (accepted, response): ``theorem t`` checks with allowed axioms, and the
    kernel's output for the body as a record's response. A host that does not
    answer raises ``lean_batch.LeanNotRun``: a run that did not run is never a
    score.

    Every verdict goes through a ``lean_batch.VerdictCache`` (salted by the
    remote environment, read once per checker): a body checked before, in this
    call or, with ``cache_dir``, in an earlier window or by admission (its
    ``--cache <dir>/lean``), is not sent to the kernel again. A 15.9 rook
    statement costs up to 20 s of kernel time (W-15); its gold program is
    checked once."""

    def __init__(self, batch_size: int = 40, host: Optional[str] = None, cache_dir: Optional[str] = None) -> None:
        if int(batch_size) < 1:
            raise ValueError(f"batch_size must be >= 1, got {batch_size}")
        self.batch_size = int(batch_size)
        self.host = host
        self.cache_dir = cache_dir or None
        self._cache = None

    def cache(self):
        """The checker's ``VerdictCache``, made at the first check."""
        from olympiad_data.tool_records import lean_batch as LB

        if self._cache is None:
            env = LB.remote_environment() if self.host is None else LB.remote_environment(self.host)
            self._cache = LB.VerdictCache(self.cache_dir, env)
        return self._cache

    def check_many(self, bodies: Sequence[str]) -> List[Tuple[bool, str]]:
        from olympiad_data.tool_records import lean_batch as LB

        kwargs = {} if self.host is None else {"host": self.host}
        items = [LB.Item(body, "", ("t",)) for body in bodies]
        verdicts = self.cache().check_many(items, self.batch_size, **kwargs)
        return [(v.ok, LB.lean_response(v.messages)) for v in verdicts]


def _read_generation(text: str, fmt: RecordFormat, tool: str = "python") -> Any:
    """The parsed call of ``text`` to ``tool``, or an ``_Unscored`` with its code."""
    try:
        call = fmt.parse_tool_record(text)
    except (ToolCallParseError, ResponseSpanError) as error:
        return _Unscored(_unparsed_code(text, fmt), f"{type(error).__name__}: {error}")
    if call.tool != tool:
        return _Unscored("wrong_tool", f"a {call.tool!r} call where the row is a {tool} record")
    reserved = [token for token in fmt.tool_reserved_strings if token in call.body]
    if reserved:
        return _Unscored("special_in_body", f"the program holds the reserved record string(s) {reserved}")
    return call


def score_tool_generations(
    generations: Sequence[str],
    gold_responses: Sequence[Any],
    fmt: RecordFormat,
    executor: Any,
    lean_checker: Optional[LeanChecker] = None,
) -> dict:
    """``exec_acc``, ``pred_acc`` and ``answer_acc`` over ``generations`` (one
    per gold).

    ``generations``: the generated text of each prompt (the full record text
    works too: the LAST call and its response are read). ``gold_responses``:
    per generation, a Python row's gold response (``str``) or a Lean row's
    ``LeanGold``. ``executor``: a running ``PyExecutor`` (its ``run_many`` runs
    every parsed Python program in one pass). ``lean_checker``: a
    ``LeanChecker``, required when a gold is a ``LeanGold``. Returns
    ``exec_acc``, ``pred_acc``, ``answer_acc``, ``num_total``,
    ``num_malformed``, ``parse_fail`` (code -> count, every code of
    ``PARSE_FAIL_CODES``; the counts sum to ``num_malformed``) and
    ``per_sample`` (a ``ToolScore`` each).
    """
    if len(generations) != len(gold_responses):
        raise ValueError(f"{len(generations)} generations for {len(gold_responses)} gold responses")
    if not generations:
        raise ValueError("no generations to score")
    tools = ["lean" if isinstance(g, LeanGold) else "python" for g in gold_responses]
    for gold, tool in zip(gold_responses, tools):
        if tool == "python" and not isinstance(gold, str):
            raise ValueError(f"a gold response is {type(gold).__name__}, not a str or a LeanGold")
    if "lean" in tools and lean_checker is None:
        raise ValueError("a Lean gold needs a lean_checker to kernel-check the generated programs")
    parsed = [_read_generation(text, fmt, tool) for text, tool in zip(generations, tools)]
    py_calls = [p for p, t in zip(parsed, tools) if t == "python" and not isinstance(p, _Unscored)]
    runs = iter(executor.run_many([c.body for c in py_calls]) if py_calls else [])
    lean_bodies = [p.body for p, t in zip(parsed, tools)
                   if t == "lean" and not isinstance(p, _Unscored) and _is_record_program(p.body)]
    checks = iter(lean_checker.check_many(lean_bodies) if lean_bodies else [])
    scores = []
    for item, gold, tool in zip(parsed, gold_responses, tools):
        if isinstance(item, _Unscored):
            scores.append(ToolScore(exec=0.0, pred=0.0, answer=0.0, predicted=None, stdout=None,
                                    malformed=item.reason, parse_fail=item.code))
            continue
        if tool == "lean":
            accepted, output = next(checks) if _is_record_program(item.body) else (False, None)
            scores.append(ToolScore(
                exec=float(accepted),
                pred=float(output is not None and output == item.response),
                answer=float(gold.answer_right(item.body)),
                predicted=item.response,
                stdout=output,
                malformed=None,
            ))
            continue
        run = next(runs)
        stdout = response_of_stdout(run.out) if run.ok else None
        scores.append(ToolScore(
            exec=float(stdout is not None and stdout == gold),
            pred=float(stdout is not None and stdout == item.response),
            answer=float(item.response == gold),
            predicted=item.response,
            stdout=stdout,
            malformed=None,
        ))
    n = len(scores)
    return {
        "exec_acc": sum(s.exec for s in scores) / n,
        "pred_acc": sum(s.pred for s in scores) / n,
        "answer_acc": sum(s.answer for s in scores) / n,
        "num_total": n,
        "num_malformed": sum(s.malformed is not None for s in scores),
        "parse_fail": {code: sum(s.parse_fail == code for s in scores) for code in PARSE_FAIL_CODES},
        "per_sample": scores,
    }


# ---------------------------------------------------------------------------
# The evaluation window (Spec 03 T-211)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ToolEvalConfig:
    """Trainer config of the tool-channel evaluation (flat trainer keys; the
    Hydra defaults live in ``configs/trainer/seed_bf16.yaml``).

    ``enabled``: score the tool channel at every evaluation window of a run
    that has a tool pool (no pool: nothing to score, the flag is not read).
    ``rows_per_stage``: held-out Python rows per stage (Spec 02 §8.1: 128).
    ``max_new_tokens``: the generation cap; the trainer refuses a window whose
    longest gold record (``ToolEvalItem.gold_new_tokens``) exceeds it, so the
    cap never truncates a correct answer. ``batch_size``: prompts per
    generation batch. ``executor_workers`` / ``executor_timeout_s``: the one
    ``PyExecutor`` of the run (2 workers: the workstation UPS; 10 s is the
    admission timeout the gold responses were computed under).
    """

    enabled: bool = True
    rows_per_stage: int = 128
    max_new_tokens: int = 512
    batch_size: int = 64
    executor_workers: int = 2
    executor_timeout_s: float = 10.0
    lean_host: str = ""  # the Lean kernel host (an ssh destination, e.g. `user@lean-box`); empty: Lean rows are counted as tool/skipped_lean
    lean_cache: str = ""  # a kernel-verdict cache directory (admission's `--cache <dir>/lean`); empty: one per window

    def __post_init__(self) -> None:
        for name in ("rows_per_stage", "max_new_tokens", "batch_size", "executor_workers"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"tool_eval_{name} must be an int >= 1, got {value!r}")
        if not float(self.executor_timeout_s) > 0.0:
            raise ValueError(f"tool_eval_executor_timeout_s must be > 0, got {self.executor_timeout_s!r}")

    @classmethod
    def from_flat_config(cls, config: Mapping[str, Any]) -> "ToolEvalConfig":
        defaults = cls()
        return cls(
            enabled=bool(config.get("tool_eval_enabled", defaults.enabled)),
            rows_per_stage=int(config.get("tool_eval_rows_per_stage", defaults.rows_per_stage)),
            max_new_tokens=int(config.get("tool_eval_max_new_tokens", defaults.max_new_tokens)),
            batch_size=int(config.get("tool_eval_batch_size", defaults.batch_size)),
            executor_workers=int(config.get("tool_eval_executor_workers", defaults.executor_workers)),
            executor_timeout_s=float(config.get("tool_eval_executor_timeout_s", defaults.executor_timeout_s)),
            lean_host=str(config.get("tool_eval_lean_host", defaults.lean_host) or ""),
            lean_cache=str(config.get("tool_eval_lean_cache", defaults.lean_cache) or ""),
        )

    def as_dict(self) -> Dict[str, Any]:
        return {
            "enabled": self.enabled,
            "rows_per_stage": self.rows_per_stage,
            "max_new_tokens": self.max_new_tokens,
            "batch_size": self.batch_size,
            "lean_host": self.lean_host,
            "lean_cache": self.lean_cache,
            "executor_workers": self.executor_workers,
            "executor_timeout_s": float(self.executor_timeout_s),
        }


@dataclass(frozen=True)
class ToolEvalItem:
    """One held-out row to score.

    ``prompt_ids``: the row's ids before its ``label_start``, the tokens
    training never supervises (the question and its newline), so the model is
    prompted with exactly what it saw before the first ``<tool_call>`` in
    training. ``gold_new_tokens``: how many tokens the admitted record has from
    ``label_start`` through EOS (the length a correct generation needs).
    ``tool``: the row's tool; a Lean item also carries its program and answer
    spans (``gold`` is then a ``LeanGold``).
    """

    stage: str
    lane: str
    seed: int
    prompt_ids: torch.Tensor
    gold_response: str
    gold_new_tokens: int
    tool: str = "python"
    gold_body: Optional[str] = None
    gold_answer_spans: Tuple[Tuple[int, int], ...] = ()

    @property
    def gold(self) -> Any:
        """What ``score_tool_generations`` takes for this row."""
        if self.tool == "lean":
            return LeanGold(self.gold_response, self.gold_body, self.gold_answer_spans)
        return self.gold_response


@dataclass(frozen=True)
class ToolEvalSet:
    """The rows one window scores, and the held-out rows it skipped by reason."""

    items: Tuple[ToolEvalItem, ...]
    # stage -> reason -> count
    skipped: Mapping[str, Mapping[str, int]]

    @property
    def num_skipped(self) -> int:
        return sum(n for reasons in self.skipped.values() for n in reasons.values())


def heldout_tool_eval_set(pool: Any, stages: Sequence[Any], rows_per_stage: int, lean: bool = False) -> ToolEvalSet:
    """The held-out rows of ``stages`` to score: the first ``rows_per_stage``
    Python rows of each stage and, with ``lean``, the first ``rows_per_stage``
    Lean rows, in pool order (admission file order, so every window scores the
    same rows and the curve compares like with like).

    ``pool``: a ``datasets.tool_variants.ToolRecordPool`` with a holdout
    modulus. A stage without held-out rows contributes nothing. Without
    ``lean`` (no ``LeanChecker`` to kernel-check a generated program) a Lean
    row is skipped and counted under ``LEAN_NO_KERNEL``. A row without its
    admitted response raises (the pool guarantees one).
    """
    if int(rows_per_stage) < 1:
        raise ValueError(f"rows_per_stage must be >= 1, got {rows_per_stage}")
    if pool.holdout_modulus is None:
        raise ValueError(
            f"tool pool {pool.pool_dir} has no holdout_modulus, so it holds out no rows "
            "and the tool channel has nothing to score"
        )
    items: List[ToolEvalItem] = []
    skipped: Dict[str, Dict[str, int]] = {}
    seen = set()
    for stage in stages:
        key = str(stage)
        if key in seen or not pool.has_heldout(key):
            continue
        seen.add(key)
        chosen = {"python": 0, "lean": 0}
        for row in pool.heldout_rows(key):
            if row.tool not in chosen:
                raise ValueError(f"held-out row {key}/{row.lane}/seed {row.seed} has unknown tool {row.tool!r}")
            if row.tool == "lean" and not lean:
                reasons = skipped.setdefault(key, {})
                reasons[LEAN_NO_KERNEL] = reasons.get(LEAN_NO_KERNEL, 0) + 1
                continue
            if chosen[row.tool] == int(rows_per_stage):
                continue
            if row.response is None or (row.tool == "lean" and row.body is None):
                raise ValueError(
                    f"held-out {row.tool} row {key}/{row.lane}/seed {row.seed} carries no admitted "
                    "response; the pool must be admitted in the Spec 03 §3.1 shape"
                )
            items.append(ToolEvalItem(
                stage=key,
                lane=row.lane,
                seed=row.seed,
                prompt_ids=row.input_ids[: row.label_start],
                gold_response=row.response,
                gold_new_tokens=row.length - row.label_start,
                tool=row.tool,
                gold_body=row.body if row.tool == "lean" else None,
                gold_answer_spans=row.answer_spans if row.tool == "lean" else (),
            ))
            chosen[row.tool] += 1
    return ToolEvalSet(items=tuple(items), skipped=skipped)


def tool_eval_metrics(
    eval_set: ToolEvalSet,
    result: Optional[Mapping[str, Any]],
    hit_limit: Sequence[bool],
) -> Dict[str, float]:
    """The wandb keys of one window, overall and per stage.

    ``result``: ``score_tool_generations`` over ``eval_set.items`` in order
    (None when the set has no items). ``hit_limit``: per item, True when the
    generation stopped at the token cap without EOS.

    Overall: ``tool/exec_acc``, ``tool/pred_acc``, ``tool/answer_acc``
    (fractions of the scored rows), ``tool/malformed`` (count), ``tool/eval_rows``
    (the denominator), ``tool/truncated`` (count at the cap), ``tool/skipped_lean``
    (Lean rows the window had no kernel for, ``LEAN_NO_KERNEL``; not scored), ``tool/parse_fail/<code>`` (count per
    ``PARSE_FAIL_CODES`` code, every code every window; they sum to
    ``tool/malformed``). Per stage the same under ``tool/stage_<id>/``. With no
    items only the counts are logged: an accuracy of nothing is not a number.
    """
    items = eval_set.items
    metrics: Dict[str, float] = {
        "tool/eval_rows": float(len(items)),
        "tool/skipped_lean": float(sum(r.get(LEAN_NO_KERNEL, 0) for r in eval_set.skipped.values())),
    }
    for stage, reasons in eval_set.skipped.items():
        metrics[f"tool/stage_{stage}/skipped_lean"] = float(reasons.get(LEAN_NO_KERNEL, 0))
    if not items:
        if result is not None:
            raise ValueError("a score result for an empty evaluation set")
        return metrics
    if result is None:
        raise ValueError(f"no score result for {len(items)} evaluation rows")
    scores = result["per_sample"]
    if len(scores) != len(items) or len(hit_limit) != len(items):
        raise ValueError(
            f"{len(items)} rows but {len(scores)} scores and {len(hit_limit)} limit flags"
        )
    groups: Dict[str, List[int]] = {"": list(range(len(items)))}
    for index, item in enumerate(items):
        groups.setdefault(f"stage_{item.stage}/", []).append(index)
    for prefix, indices in groups.items():
        n = len(indices)
        metrics[f"tool/{prefix}exec_acc"] = sum(scores[i].exec for i in indices) / n
        metrics[f"tool/{prefix}pred_acc"] = sum(scores[i].pred for i in indices) / n
        metrics[f"tool/{prefix}answer_acc"] = sum(scores[i].answer for i in indices) / n
        metrics[f"tool/{prefix}malformed"] = float(sum(scores[i].malformed is not None for i in indices))
        for code in PARSE_FAIL_CODES:
            metrics[f"tool/{prefix}parse_fail/{code}"] = float(sum(scores[i].parse_fail == code for i in indices))
        metrics[f"tool/{prefix}eval_rows"] = float(n)
        metrics[f"tool/{prefix}truncated"] = float(sum(bool(hit_limit[i]) for i in indices))
    return metrics
