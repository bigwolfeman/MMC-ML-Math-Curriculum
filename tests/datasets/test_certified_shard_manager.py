from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from types import SimpleNamespace

import pytest
import torch

from olympiad_data.core.types import Domain, Problem, ReasoningStep
from olympiad_data.datasets.shard_manager import ShardConfig, ShardManager


def _problem(problem_type: str = "certified_shard_probe") -> Problem:
    return Problem(
        question_template="{{COMPUTE_QUERY}} $2 + 2$?",
        steps=(ReasoningStep("$2 + 2 = 4$"),),
        answer="4",
        stage=1,
        domain=Domain.ARITHMETIC,
        problem_type=problem_type,
        difficulty=0.5,
    )


def _crt_problem(problem_type: str = "real_certified_crt") -> Problem:
    return Problem(
        question_template="CRT fixture.",
        steps=(
            ReasoningStep("given: x==1 mod 6, x==7 mod 10"),
            ReasoningStep("goal: construct residue class if it exists"),
            ReasoningStep("signals: moduli share gcd 2"),
            ReasoningStep("recognize: strategy=crt_construction, cue=compatibility_gate"),
            ReasoningStep("construct: x=7+10t"),
            ReasoningStep("rewrite: 7+10t==1 mod 6"),
            ReasoningStep("check: residues agree modulo gcd"),
        ),
        answer="compatible",
        stage=16,
        domain=Domain.NUMBER_THEORY,
        problem_type=problem_type,
        difficulty=1.0,
    )


class FixedGenerator:
    def __init__(
        self,
        problem_type: str = "accepted",
        problem: Problem | None = None,
    ) -> None:
        self.problem_type = problem_type
        self.problem = problem
        self.calls = 0

    def generate(self, **kwargs) -> Problem:
        self.calls += 1
        if self.problem is not None:
            return self.problem
        return _problem(self.problem_type)


class SeedEchoGenerator:
    """Generator whose complete sample content is controlled by the supplied RNG."""

    problem_type = "seed_echo"

    def generate(self, *, _rng, **kwargs) -> Problem:
        value = _rng.randint(100_000, 999_999)
        return Problem(
            question_template=f"Compute ${value} + 0$?",
            steps=(ReasoningStep(f"${value} + 0 = {value}$"),),
            answer=str(value),
            stage=1,
            domain=Domain.ARITHMETIC,
            problem_type=self.problem_type,
            difficulty=0.5,
        )


class CountingTokenizer:
    pad_token_id = 0
    eos_token_id = 99

    def __init__(self) -> None:
        self.calls = 0

    def __call__(
        self,
        text: str,
        return_tensors=None,
        return_offsets_mapping: bool = True,
        add_special_tokens: bool = True,
    ) -> dict:
        self.calls += 1
        input_ids = [(ord(ch) % 50) + 1 for ch in text]
        return {
            "input_ids": input_ids,
            "offset_mapping": [(idx, idx + 1) for idx in range(len(input_ids))],
        }


class PassthroughSpinner:
    def spin_problem(self, problem: Problem) -> SimpleNamespace:
        return SimpleNamespace(
            question=problem.question_template,
            steps=problem.steps,
            answer=problem.answer,
            original=problem,
        )

    def spin_problem_deterministic(self, problem: Problem, *, seed: int) -> SimpleNamespace:
        return self.spin_problem(problem)


class PassthroughFormatter:
    def format(self, spun_problem: SimpleNamespace) -> SimpleNamespace:
        text = f"{spun_problem.question}\n<|S|>\n{spun_problem.answer}"
        return SimpleNamespace(text=text, scratch_start_idx=len(spun_problem.question) + 1)


@dataclass(frozen=True)
class Check:
    id: str
    backend: str
    kind: str
    status: str
    message: str
    details: tuple[str, ...] = ()
    elapsed_ms: float | None = None


@dataclass(frozen=True)
class Report:
    required_level: str
    achieved_level: str
    checks: tuple[Check, ...]
    policy_name: str = "test"
    certifier_version: str = "test-v1"


@dataclass(frozen=True)
class CertifiedProblem:
    problem: Problem
    report: Report


def _manager(tmp_path, *, shard_size: int = 1) -> tuple[ShardManager, CountingTokenizer]:
    tokenizer = CountingTokenizer()
    manager = ShardManager(
        tokenizer=tokenizer,
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(
            shard_size=shard_size,
            max_seq_len=128,
            generation_workers=1,
            require_certification=True,
            min_certification_level="C2_proof_leaf",
            certification_manifest=True,
            certification_manifest_dir=tmp_path / "manifests",
            max_certification_attempts=2,
        ),
        seed=123,
    )
    return manager, tokenizer


def test_certified_shard_raises_on_certification_failure_without_tokenizing_or_error_sample(
    monkeypatch,
    tmp_path,
) -> None:
    generator = FixedGenerator(problem_type="reject_me")
    manager, tokenizer = _manager(tmp_path)

    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )

    def reject(problem, *, required_level=None, policy=None):
        assert policy == "olympiad_certified"
        raise RuntimeError("not certified")

    monkeypatch.setattr(
        "olympiad_data.datasets.shard_manager._certify_problem_for_training",
        reject,
    )

    with pytest.raises(RuntimeError, match="Certified shard generation failed for stage 1, sample 0"):
        manager._generate_shard(stage=1)

    assert generator.calls == 2
    assert tokenizer.calls == 0
    assert not list((tmp_path / "manifests").glob("*.json"))


def test_certified_shard_persists_manifest_for_only_accepted_samples(monkeypatch, tmp_path) -> None:
    generator = FixedGenerator(problem_type="accepted")
    manager, tokenizer = _manager(tmp_path, shard_size=2)
    accepted_problem_types: list[str] = []

    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )

    def accept(problem, *, required_level=None, policy=None):
        assert policy == "olympiad_certified"
        accepted_problem_types.append(problem.problem_type)
        return CertifiedProblem(
            problem=problem,
            report=Report(
                required_level=required_level,
                achieved_level="C2_proof_leaf",
                checks=(
                    Check(
                        id="trace-shape",
                        backend="strategy",
                        kind="trace_shape",
                        status="verified",
                        message="ok",
                    ),
                ),
            ),
        )

    monkeypatch.setattr(
        "olympiad_data.datasets.shard_manager._certify_problem_for_training",
        accept,
    )

    shard = manager._generate_shard(stage=1)

    assert shard.problem_types == ["accepted", "accepted"]
    assert "error" not in shard.problem_types
    assert tokenizer.calls == 2
    assert accepted_problem_types == ["accepted", "accepted"]

    manifest_path = tmp_path / "manifests" / "stage_1_certification_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["stage"] == "1"
    assert manifest["required_level"] == "C2_proof_leaf"
    assert [sample["problem_type"] for sample in manifest["samples"]] == [
        "accepted",
        "accepted",
    ]
    assert [sample["index"] for sample in manifest["samples"]] == [0, 1]
    assert manifest["samples"][0]["checks"] == [
        {
            "id": "trace-shape",
            "backend": "strategy",
            "kind": "trace_shape",
            "status": "verified",
            "message": "ok",
            "details": [],
            "elapsed_ms": None,
        }
    ]


def test_certified_shard_uses_real_certifier_before_tokenization(monkeypatch, tmp_path) -> None:
    generator = FixedGenerator(problem=_crt_problem())
    manager, tokenizer = _manager(tmp_path)

    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )

    shard = manager._generate_shard(stage=16)

    assert shard.problem_types == ["real_certified_crt"]
    assert tokenizer.calls == 1

    manifest_path = tmp_path / "manifests" / "stage_16_certification_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["samples"][0]["achieved_level"] == "C2_proof_leaf"
    assert any(
        check["backend"] == "z3"
        and check["kind"] == "crt_compatibility"
        and check["status"] == "verified"
        for check in manifest["samples"][0]["checks"]
    )


def test_string_stage_shard_state_regenerates_exact_next_samples(monkeypatch, tmp_path) -> None:
    generator = SeedEchoGenerator()
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )

    def accept(problem, *, required_level=None, policy=None):
        return CertifiedProblem(
            problem=problem,
            report=Report(required_level=required_level, achieved_level="C2_proof_leaf", checks=()),
        )

    monkeypatch.setattr(
        "olympiad_data.datasets.shard_manager._certify_problem_for_training", accept
    )
    first, _ = _manager(tmp_path / "first", shard_size=8)
    first.warmup(["2.1"], priority_stages=["2.1"])
    for _ in range(3):
        first.get_sample("2.1")
    state = first.state_dict()
    original_epoch = first._shards["2.1"].input_ids.clone()
    # Stay below the 80% asynchronous regeneration threshold so this assertion
    # isolates cursor/permutation restoration from the next-epoch check below.
    expected = [first.get_sample("2.1")["input_ids"].clone() for _ in range(4)]

    restored, _ = _manager(tmp_path / "restored", shard_size=8)
    restored.load_state_dict(state)
    actual = [restored.get_sample("2.1")["input_ids"] for _ in range(4)]

    assert all(torch.equal(left, right) for left, right in zip(expected, actual, strict=True))
    assert state["version"] == 2
    assert state["shards"]["2.1"]["generation_epoch"] == 0
    assert state["next_generation_epochs"]["2.1"] == 1

    first._regenerate_shard("2.1")
    restored._regenerate_shard("2.1")
    assert first._shards["2.1"].generation_epoch == 1
    assert restored._shards["2.1"].generation_epoch == 1
    assert not torch.equal(original_epoch, first._shards["2.1"].input_ids)
    assert torch.equal(
        first._shards["2.1"].input_ids,
        restored._shards["2.1"].input_ids,
    )


def test_lazy_resume_only_regenerates_hot_stage(monkeypatch, tmp_path) -> None:
    """Cold resume with hot_stages regenerates ONLY the current stage synchronously;
    review/lookback stages regenerate on demand, correctly, at the restored epoch.

    Guards the lazy-resume fix for the pathological cold-start where the resident
    set is the whole review window (measured 128 shards x 10k). If someone reverts
    load_state_dict to regenerate every resident shard up front, the generate-call
    count below jumps from 1 to len(stages) and this fails.
    """
    generator = SeedEchoGenerator()
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )

    def accept(problem, *, required_level=None, policy=None):
        return CertifiedProblem(
            problem=problem,
            report=Report(required_level=required_level, achieved_level="C2_proof_leaf", checks=()),
        )

    monkeypatch.setattr(
        "olympiad_data.datasets.shard_manager._certify_problem_for_training", accept
    )

    stages = ["2.1", "3.1", "4.1"]
    first, _ = _manager(tmp_path / "first", shard_size=8)
    for s in stages:
        first.get_sample(s)  # force each shard resident
    for _ in range(3):
        first.get_sample("3.1")  # advance the hot stage's cursor
    state = first.state_dict()
    assert set(state["stages"]) == set(stages)

    # FULL restore (hot_stages=None) — original behavior, every shard resident.
    full, _ = _manager(tmp_path / "full", shard_size=8)
    full.load_state_dict(state)
    assert set(full._shards) == set(stages)
    expected_hot = [full.get_sample("3.1")["input_ids"].clone() for _ in range(4)]

    # LAZY restore — only the current stage "3.1" is regenerated synchronously.
    lazy, _ = _manager(tmp_path / "lazy", shard_size=8)
    calls = {"n": 0}
    orig_gen = lazy._generate_shard

    def counting_gen(stage, *a, **k):
        calls["n"] += 1
        return orig_gen(stage, *a, **k)

    monkeypatch.setattr(lazy, "_generate_shard", counting_gen)
    lazy.load_state_dict(state, hot_stages={"3.1"})

    assert calls["n"] == 1                      # ONLY the hot stage generated up front
    assert set(lazy._shards) == {"3.1"}         # cold stages absent (regen on demand)
    for s in stages:                            # epoch counters restored for ALL stages
        assert s in lazy._next_generation_epochs

    # Hot stage resumes at the exact cursor/epoch → same next samples as full restore.
    actual_hot = [lazy.get_sample("3.1")["input_ids"] for _ in range(4)]
    assert all(torch.equal(l, r) for l, r in zip(expected_hot, actual_hot, strict=True))

    # A COLD stage regenerates on demand at the restored NEXT epoch, bit-identical
    # to a full-restore manager that regenerates the same stage.
    full._regenerate_shard("2.1")
    lazy.get_sample("2.1")
    assert "2.1" in lazy._shards
    assert lazy._shards["2.1"].generation_epoch == full._shards["2.1"].generation_epoch == 1
    assert torch.equal(lazy._shards["2.1"].input_ids, full._shards["2.1"].input_ids)


def test_consecutive_generation_epochs_are_fresh_and_reproducible(monkeypatch, tmp_path) -> None:
    generator = SeedEchoGenerator()
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )
    manager = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(shard_size=8, max_seq_len=128, generation_workers=1),
        seed=123,
    )

    epoch_zero = manager._generate_shard("3.1.2")
    epoch_one = manager._generate_shard("3.1.2")
    replay_one = manager._generate_shard("3.1.2", generation_epoch=1)

    assert epoch_zero.generation_epoch == 0
    assert epoch_one.generation_epoch == 1
    assert not torch.equal(epoch_zero.input_ids, epoch_one.input_ids)
    assert torch.equal(epoch_one.input_ids, replay_one.input_ids)
    assert torch.equal(
        epoch_one.state_dict()["indices"],
        replay_one.state_dict()["indices"],
    )


def test_depletion_regeneration_installs_fresh_epoch(monkeypatch, tmp_path) -> None:
    generator = SeedEchoGenerator()
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )
    manager = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(
            shard_size=8,
            max_seq_len=128,
            prefetch_threshold=0.5,
            generation_workers=1,
        ),
        seed=123,
    )
    manager.warmup(["3.1.2"], priority_stages=["3.1.2"])
    epoch_zero = manager._shards["3.1.2"].input_ids.clone()
    for _ in range(5):
        manager.get_sample("3.1.2")
    manager._quiesce_background_generation()

    assert manager._shards["3.1.2"].generation_epoch == 1
    assert not torch.equal(epoch_zero, manager._shards["3.1.2"].input_ids)
    assert manager.state_dict()["next_generation_epochs"]["3.1.2"] == 2


def test_legacy_fixed_shard_state_resumes_as_epoch_zero(monkeypatch, tmp_path) -> None:
    generator = SeedEchoGenerator()
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )
    original = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(shard_size=8, max_seq_len=128, generation_workers=1),
        seed=123,
    )
    original.warmup(["3.1.2"], priority_stages=["3.1.2"])
    for _ in range(3):
        original.get_sample("3.1.2")
    legacy = copy.deepcopy(original.state_dict())
    legacy["version"] = 1
    legacy.pop("next_generation_epochs")
    legacy["shards"]["3.1.2"].pop("generation_epoch")
    expected = original.get_sample("3.1.2")["input_ids"].clone()

    restored = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(shard_size=8, max_seq_len=128, generation_workers=1),
        seed=123,
    )
    restored.load_state_dict(legacy)

    assert restored._shards["3.1.2"].generation_epoch == 0
    assert torch.equal(restored.get_sample("3.1.2")["input_ids"], expected)
    restored._regenerate_shard("3.1.2")
    assert restored._shards["3.1.2"].generation_epoch == 1


def test_resume_preserves_next_epoch_for_an_evicted_stage(monkeypatch, tmp_path) -> None:
    generator = SeedEchoGenerator()
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )
    original = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(shard_size=8, max_seq_len=128, generation_workers=1),
        seed=123,
    )
    original.warmup(["3.1.2"], priority_stages=["3.1.2"])
    original._regenerate_shard("3.1.2")
    original.evict_stage("3.1.2")
    snapshot = original.state_dict()
    expected = original._generate_shard("3.1.2")

    restored = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(shard_size=8, max_seq_len=128, generation_workers=1),
        seed=123,
    )
    restored.load_state_dict(snapshot)
    actual = restored._generate_shard("3.1.2")

    assert snapshot["stages"] == ()
    assert snapshot["next_generation_epochs"]["3.1.2"] == 2
    assert expected.generation_epoch == actual.generation_epoch == 2
    assert torch.equal(expected.input_ids, actual.input_ids)
    assert torch.equal(
        expected.state_dict()["indices"],
        actual.state_dict()["indices"],
    )


def test_shard_cache_enforces_lru_cap(monkeypatch, tmp_path) -> None:
    generator = FixedGenerator(problem_type="lru_fixture")
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )
    manager = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(
            shard_size=2,
            max_seq_len=128,
            generation_workers=1,
            require_certification=False,
            max_cached_shards=2,
        ),
        seed=123,
    )

    manager.warmup(["2.1", "2.2", "2.3"], priority_stages=["2.1", "2.2", "2.3"])

    assert len(manager._shards) == 2
    assert set(manager._shards) == {"2.2", "2.3"}


def test_live_restore_reuses_resident_shard_without_generation(monkeypatch, tmp_path) -> None:
    generator = FixedGenerator(problem_type="live_restore_fixture")
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )
    manager = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(
            shard_size=8,
            max_seq_len=128,
            generation_workers=1,
            require_certification=False,
            max_cached_shards=2,
        ),
        seed=123,
    )
    manager.warmup(["2.1"], priority_stages=["2.1"])
    for _ in range(3):
        manager.get_sample("2.1")
    consumed_state = manager.state_dict()
    expected = manager.get_sample("2.1")["input_ids"].clone()

    def fail_generate(*args, **kwargs):
        raise AssertionError("live rollback cold-regenerated a resident shard")

    monkeypatch.setattr(manager, "_generate_shard", fail_generate)
    report = manager.restore_live_state(consumed_state)
    assert manager._shards["2.1"].consumed == 3
    actual = manager.get_sample("2.1")["input_ids"]

    assert torch.equal(actual, expected)
    assert manager._shards["2.1"].consumed == 4
    assert report["reused_shards"] == 1
    assert report["regenerated_shards"] == 0


def test_live_restore_regenerates_only_missing_snapshot_shards(monkeypatch, tmp_path) -> None:
    generator = FixedGenerator(problem_type="partial_live_restore_fixture")
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )
    manager = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(
            shard_size=4,
            max_seq_len=128,
            generation_workers=1,
            require_certification=False,
            max_cached_shards=3,
        ),
        seed=123,
    )
    manager.warmup(["2.1", "2.2"], priority_stages=["2.1", "2.2"])
    consumed_state = manager.state_dict()
    manager.evict_stage("2.2")

    original_generate = manager._generate_shard
    generated = []

    def record_generate(stage, difficulty=1.0, **kwargs):
        generated.append(stage)
        return original_generate(stage, difficulty, **kwargs)

    monkeypatch.setattr(manager, "_generate_shard", record_generate)
    report = manager.restore_live_state(consumed_state)

    assert generated == ["2.2"]
    assert set(manager._shards) == {"2.1", "2.2"}
    assert report["reused_shards"] == 1
    assert report["regenerated_shards"] == 1


def test_live_restore_reconstructs_snapshot_epoch_after_regeneration(monkeypatch, tmp_path) -> None:
    generator = SeedEchoGenerator()
    monkeypatch.setattr(
        "olympiad_data.generators.registry.GeneratorRegistry.for_stage",
        lambda stage: [generator],
    )
    manager = ShardManager(
        tokenizer=CountingTokenizer(),
        word_spinner=PassthroughSpinner(),
        formatter=PassthroughFormatter(),
        config=ShardConfig(
            shard_size=8,
            max_seq_len=128,
            generation_workers=1,
            require_certification=False,
            max_cached_shards=2,
        ),
        seed=123,
    )
    manager.warmup(["2.1"], priority_stages=["2.1"])
    for _ in range(3):
        manager.get_sample("2.1")
    snapshot = manager.state_dict()
    expected_next = manager.get_sample("2.1")["input_ids"].clone()

    manager._regenerate_shard("2.1")
    epoch_one = manager._shards["2.1"].input_ids.clone()
    assert manager._shards["2.1"].generation_epoch == 1

    report = manager.restore_live_state(snapshot)
    assert report["reused_shards"] == 0
    assert report["regenerated_shards"] == 1
    assert manager._shards["2.1"].generation_epoch == 0
    assert torch.equal(manager.get_sample("2.1")["input_ids"], expected_next)

    manager._regenerate_shard("2.1")
    assert manager._shards["2.1"].generation_epoch == 1
    assert torch.equal(manager._shards["2.1"].input_ids, epoch_one)
