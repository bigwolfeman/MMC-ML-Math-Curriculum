"""Gate for repair-queue D-9: overlong samples are REJECTED, not clipped.

The token ceiling is enforced with RIGHT-side truncation and the answer block
``<|A|> ... <|/A|>`` is the LAST thing in a formatted sample, so clipping an
overlong sample amputates the answer -- and answer tokens carry 10-15x loss
weight, so the weighting then lands on whatever fragment survived. Before this
gate, ``_generate_shard`` had no length reject-path at all: the only length
control was ``actual_max_len = min(actual_max_len, max_seq_len)`` at shard
assembly, which clips silently.

These tests fail against that pre-repair behaviour. Each one either

  * asserts the emitted sample is a *resampled short draw* rather than a
    ``max_seq_len``-length prefix of the overlong one, or
  * asserts the rejection/exhaustion was COUNTED, which the old code had no
    counter for at all.

Both shard-generation paths are covered: the certified per-sample path
(``require_certification=True``, which is the production default per
``train_olympiad.py``) and the batched non-certified path.
"""
from __future__ import annotations

import threading
from types import SimpleNamespace

import pytest
import torch

from olympiad_data.datasets import shard_manager as shard_manager_module
from olympiad_data.datasets.shard_manager import ShardConfig, ShardManager
from olympiad_data.datasets.synthetic import (
    LengthGateTelemetry,
    SampleTooLongError,
    SyntheticMathDataset,
    check_token_length,
)


MAX_SEQ_LEN = 64
LONG_BODY_CHARS = 200      # -> ~207 tokens, comfortably over MAX_SEQ_LEN
SHORT_BODY_CHARS = 10      # -> ~17 tokens, comfortably under


class CharTokenizer:
    """One token per character; mirrors an HF fast tokenizer's call shape."""

    pad_token_id = 0
    eos_token_id = 99

    def _encode_one(self, text: str) -> dict:
        input_ids = [(ord(ch) % 50) + 1 for ch in text]
        return {
            "input_ids": input_ids,
            "offset_mapping": [(i, i + 1) for i in range(len(input_ids))],
        }

    def __call__(
        self,
        text,
        return_tensors=None,
        return_offsets_mapping=True,
        add_special_tokens=True,
    ):
        if isinstance(text, (list, tuple)):
            encodings = [self._encode_one(item) for item in text]
            return {
                "input_ids": [e["input_ids"] for e in encodings],
                "offset_mapping": [e["offset_mapping"] for e in encodings],
            }
        return self._encode_one(text)

    def encode(self, text, add_special_tokens=True):
        return self._encode_one(text)["input_ids"]


class _Problem:
    """Minimal Problem stand-in carrying only what the shard path reads."""

    def __init__(self, body: str, index: int) -> None:
        self.body = body
        self.index = index
        self.problem_type = "length_gate_probe"
        self.difficulty = 0.5
        self.stage = "gate"


class ScriptedGenerator:
    """Emits an overlong problem for its first ``n_overlong`` draws.

    A shard slot's first draw therefore overflows and every resample fits,
    which is exactly the situation the gate exists for. Thread-safe because
    shard generation may run on a ThreadPoolExecutor.
    """

    def __init__(self, n_overlong: int) -> None:
        self.n_overlong = n_overlong
        self.calls = 0
        self._lock = threading.Lock()

    def generate(self, **kwargs):
        with self._lock:
            self.calls += 1
            call = self.calls
        overlong = self.n_overlong < 0 or call <= self.n_overlong
        body = "L" * LONG_BODY_CHARS if overlong else "s" * SHORT_BODY_CHARS
        return _Problem(body, call)


class _Formatter:
    """Formats a problem as ``question <|S|> body`` with a known boundary."""

    PREFIX = "Q?<|S|>"

    def format(self, problem):
        text = f"{self.PREFIX}{problem.body}"
        return SimpleNamespace(
            text=text,
            scratch_start_idx=len(self.PREFIX),
            stage="gate",
            problem=problem,
        )


class _Spinner:
    def spin_problem(self, problem):
        return problem


def _install_stage(monkeypatch, generator) -> None:
    """Point the shard path at exactly one stub generator."""
    from olympiad_data.generators.registry import GeneratorRegistry

    monkeypatch.setattr(
        GeneratorRegistry,
        "for_stage",
        classmethod(lambda cls, stage, **kw: [generator]),
    )
    from olympiad_data.datasets import sample_draw

    monkeypatch.setattr(
        sample_draw,
        "get_stage_config",
        lambda stage: SimpleNamespace(max_digits=None, min_digits=None),
    )


def _make_manager(**config_kwargs) -> ShardManager:
    config = ShardConfig(
        shard_size=config_kwargs.pop("shard_size", 4),
        max_seq_len=MAX_SEQ_LEN,
        generation_workers=1,
        certification_manifest=False,
        **config_kwargs,
    )
    return ShardManager(
        tokenizer=CharTokenizer(),
        word_spinner=_Spinner(),
        formatter=_Formatter(),
        config=config,
        seed=1234,
    )


def _accept_all_certification(monkeypatch) -> None:
    """Stub the certifier so the certified path can be exercised standalone."""
    monkeypatch.setattr(
        shard_manager_module,
        "_certify_problem_for_training",
        lambda problem, required_level=None, policy=None: SimpleNamespace(
            problem=problem,
            report=SimpleNamespace(checks=(), required_level=required_level),
        ),
    )


def _row_content_len(shard, row: int) -> int:
    """Number of real (non-padding) tokens in a stored shard row."""
    return int(shard.attention_mask[row].sum().item())


# ---------------------------------------------------------------------------
# The core claim: reject-and-resample, not clip
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("require_certification", [False, True])
def test_overlong_sample_is_resampled_not_clipped(monkeypatch, require_certification):
    """An overlong draw must be replaced by a fitting redraw.

    Pre-repair this shard came back with every row exactly ``max_seq_len``
    long -- a right-side prefix of the overlong text with the answer block cut
    off. The assertion on content length is what fails there.
    """
    shard_size = 4
    # The very first draw overflows; every later draw fits. Both the certified
    # (per-sample, sequential) and batched paths must therefore emit 4 short
    # rows and 0 clipped ones.
    generator = ScriptedGenerator(n_overlong=1)
    _install_stage(monkeypatch, generator)
    if require_certification:
        _accept_all_certification(monkeypatch)

    mgr = _make_manager(
        shard_size=shard_size,
        require_certification=require_certification,
    )
    try:
        shard = mgr._generate_shard("gate", 0.5)

        assert shard.input_ids.shape[0] == shard_size
        for row in range(shard_size):
            content = _row_content_len(shard, row)
            assert content <= MAX_SEQ_LEN, (
                f"row {row} kept {content} tokens, above max_seq_len={MAX_SEQ_LEN}"
            )
            assert content != MAX_SEQ_LEN, (
                f"row {row} is exactly max_seq_len -- that is the right-side CLIP "
                "of the overlong draw, not a resample"
            )
            # The short body is ~17 tokens; a clipped long body would be 64.
            assert content < len(_Formatter.PREFIX) + SHORT_BODY_CHARS + 2, (
                f"row {row} kept {content} tokens; expected the short redraw"
            )

        # ... and the rejection must be COUNTED, not just quietly avoided.
        counts = mgr.length_gate.stage_counts("gate")
        assert counts["rejected"] >= 1, (
            f"expected the overlong draw to be counted, got {counts}"
        )
        assert counts["exhausted"] == 0, counts
        assert counts["max_token_len"] > MAX_SEQ_LEN, counts
    finally:
        mgr.shutdown()


@pytest.mark.parametrize("require_certification", [False, True])
def test_rejection_is_visible_in_get_summary(monkeypatch, require_certification):
    """Telemetry has to reach the operator-facing summary, not just an attribute."""
    generator = ScriptedGenerator(n_overlong=2)
    _install_stage(monkeypatch, generator)
    if require_certification:
        _accept_all_certification(monkeypatch)

    mgr = _make_manager(shard_size=2, require_certification=require_certification)
    try:
        mgr._generate_shard("gate", 0.5)
        summary = mgr.get_summary()

        assert "length_gate" in summary, "length gate telemetry missing from summary"
        assert summary["length_gate"]["rejected"] >= 2, summary["length_gate"]
        assert summary["length_gate"]["by_stage"]["gate"]["rejected"] >= 2
        assert summary["config"]["enforce_length_gate"] is True
    finally:
        mgr.shutdown()


# ---------------------------------------------------------------------------
# A stage that can NEVER fit must surface loudly, and must not spin forever
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("require_certification", [False, True])
def test_unfittable_stage_exhausts_bounded_and_is_counted(
    monkeypatch, caplog, require_certification
):
    generator = ScriptedGenerator(n_overlong=-1)  # every draw overflows
    _install_stage(monkeypatch, generator)
    if require_certification:
        _accept_all_certification(monkeypatch)

    mgr = _make_manager(
        shard_size=2,
        require_certification=require_certification,
        max_length_attempts=3,
    )
    try:
        with caplog.at_level("ERROR"):
            shard = mgr._generate_shard("gate", 0.5)

        counts = mgr.length_gate.stage_counts("gate")
        assert counts["exhausted"] == 2, (
            f"every slot should record exactly one exhaustion, got {counts}"
        )
        assert counts["rejected"] >= 2, counts

        # Bounded: the generator must not have been called an unbounded number
        # of times. 2 slots x 3 attempts is the ceiling.
        assert generator.calls <= 2 * 3, f"retry budget not bounded: {generator.calls}"

        # Loud: the operator has to be able to see WHICH stage cannot fit.
        messages = [rec.getMessage() for rec in caplog.records]
        assert any("Length gate exhausted" in msg for msg in messages), messages
        assert any("stage gate" in msg for msg in messages), messages

        # Under the default `clip` policy the run continues on a clipped
        # sample -- lossy, but now counted and named rather than silent.
        assert shard.input_ids.shape[1] == MAX_SEQ_LEN
    finally:
        mgr.shutdown()


@pytest.mark.parametrize("require_certification", [False, True])
def test_error_policy_fails_closed(monkeypatch, require_certification):
    generator = ScriptedGenerator(n_overlong=-1)
    _install_stage(monkeypatch, generator)
    if require_certification:
        _accept_all_certification(monkeypatch)

    mgr = _make_manager(
        shard_size=1,
        require_certification=require_certification,
        max_length_attempts=2,
        length_gate_policy="error",
    )
    try:
        with pytest.raises(SampleTooLongError) as excinfo:
            mgr._generate_shard("gate", 0.5)
        assert "max_seq_len" in str(excinfo.value)
    finally:
        mgr.shutdown()


def test_disabling_the_gate_reproduces_the_silent_clip(monkeypatch):
    """The pre-repair behaviour, kept behind an explicit opt-out.

    This is the control for the tests above: with the gate off, the overlong
    draw survives to shard assembly and is right-clipped with no counter.
    """
    generator = ScriptedGenerator(n_overlong=-1)
    _install_stage(monkeypatch, generator)

    mgr = _make_manager(shard_size=2, enforce_length_gate=False)
    try:
        shard = mgr._generate_shard("gate", 0.5)
        assert shard.input_ids.shape[1] == MAX_SEQ_LEN
        assert _row_content_len(shard, 0) == MAX_SEQ_LEN, "expected a right-side clip"
        assert mgr.length_gate.total_rejected == 0
        assert mgr.length_gate.total_exhausted == 0
    finally:
        mgr.shutdown()


def test_invalid_gate_config_is_rejected():
    with pytest.raises(ValueError, match="length_gate_policy"):
        ShardManager(
            tokenizer=CharTokenizer(),
            word_spinner=_Spinner(),
            formatter=_Formatter(),
            config=ShardConfig(length_gate_policy="truncate"),
        )
    with pytest.raises(ValueError, match="max_length_attempts"):
        ShardManager(
            tokenizer=CharTokenizer(),
            word_spinner=_Spinner(),
            formatter=_Formatter(),
            config=ShardConfig(max_length_attempts=0),
        )


# ---------------------------------------------------------------------------
# The on-the-fly dataset path shares the same rule
# ---------------------------------------------------------------------------


class _Mixer:
    def __init__(self, generator) -> None:
        self.generator = generator
        self.current_stage = "gate"

    def generate_single(self):
        return self.generator.generate()


def _make_dataset(generator, **kwargs) -> SyntheticMathDataset:
    return SyntheticMathDataset(
        tokenizer=CharTokenizer(),
        curriculum_mixer=_Mixer(generator),
        word_spinner=_Spinner(),
        formatter=_Formatter(),
        max_seq_len=MAX_SEQ_LEN,
        **kwargs,
    )


def test_synthetic_dataset_resamples_instead_of_truncating():
    dataset = _make_dataset(ScriptedGenerator(n_overlong=1))
    sample = dataset._generate_sample()

    assert len(sample["input_ids"]) <= MAX_SEQ_LEN
    assert len(sample["input_ids"]) != MAX_SEQ_LEN, "that is the clip, not a resample"
    assert dataset.length_gate.total_rejected == 1
    assert dataset.length_gate.total_exhausted == 0


def test_synthetic_dataset_exhaustion_is_counted_and_bounded():
    generator = ScriptedGenerator(n_overlong=-1)
    dataset = _make_dataset(generator, max_length_attempts=3)
    sample = dataset._generate_sample()

    assert generator.calls == 3, f"retry budget not bounded: {generator.calls}"
    assert dataset.length_gate.total_rejected == 3
    assert dataset.length_gate.total_exhausted == 1
    assert len(sample["input_ids"]) == MAX_SEQ_LEN  # clip policy, now counted


def test_synthetic_dataset_error_policy_is_not_swallowed_by_iter():
    """`__iter__`'s blanket except must not turn a fail-closed gate into a spin."""
    dataset = _make_dataset(
        ScriptedGenerator(n_overlong=-1),
        max_length_attempts=2,
        length_gate_policy="error",
    )
    with pytest.raises(SampleTooLongError):
        next(iter(dataset))


# ---------------------------------------------------------------------------
# The shared primitives
# ---------------------------------------------------------------------------


def test_check_token_length_is_the_single_rule():
    assert check_token_length([0] * 512, 512).fits
    assert check_token_length(torch.zeros(512), 512).fits
    verdict = check_token_length([0] * 560, 512)
    assert not verdict.fits
    assert verdict.overflow == 48


def test_telemetry_merges_worker_snapshots():
    """Parallel warmup generates shards in a separate PROCESS; counters must
    survive the trip back or an unfittable stage stays invisible."""
    parent = LengthGateTelemetry()
    parent.record_rejection("62.7", 594)

    worker = LengthGateTelemetry()
    worker.record_rejection("62.7", 600)
    worker.record_exhaustion("84.3", 559)

    parent.merge(worker.snapshot())
    snap = parent.snapshot()

    assert snap["rejected"] == 2
    assert snap["exhausted"] == 1
    assert snap["by_stage"]["62.7"]["max_token_len"] == 600
    assert snap["by_stage"]["84.3"]["exhausted"] == 1
