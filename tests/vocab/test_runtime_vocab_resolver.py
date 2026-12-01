import json
from pathlib import Path

import numpy as np
import pytest

from olympiad_data.vocab.compact_extend import append_texts_to_vocab_map
from olympiad_data.vocab.runtime_resolver import (
    audit_stage_tokens,
    check_append_only_prefix,
    require_append_only_prefix,
    resolve_runtime_vocab_map,
)


def _write_map(path: Path, compact_to_full: list[int], full_size: int = 8) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    c2f = np.asarray(compact_to_full, dtype=np.int32)
    f2c = np.full((full_size,), -1, dtype=np.int32)
    for compact_id, full_id in enumerate(c2f.tolist()):
        f2c[full_id] = compact_id
    np.save(path / "compact_to_full.i32.npy", c2f)
    np.save(path / "full_to_compact.i32.npy", f2c)
    np.save(path / "token_counts.i64.npy", np.zeros((len(c2f),), dtype=np.int64))
    (path / "meta.json").write_text(
        json.dumps(
            {
                "full_vocab_size": full_size,
                "compact_vocab_size": len(c2f),
            }
        ),
        encoding="utf-8",
    )
    return path


def _stage64_generator_names() -> list[str]:
    import olympiad_data.generators  # noqa: F401
    from olympiad_data.generators.registry import GeneratorRegistry

    names = []
    for stage in [f"64.{i}" for i in range(1, 14)]:
        names.extend(GeneratorRegistry.for_stage(stage, instantiate=False))
    return names


def _require_stage64() -> None:
    if not _stage64_generator_names():
        pytest.skip("current repo state has no registered Stage 64 generators")


def _stage64_audit(base_tokenizer, map_dir):
    """The stage-64 audit, run with the settings every test here shares."""
    return audit_stage_tokens(
        tokenizer=base_tokenizer,
        map_dir=map_dir,
        formatter=base_tokenizer._test_formatter,
        stage_ids=[64],
        samples_per_problem_type=1,
        default_generation_samples=1,
        seed=64_000,
    )


# The one token stage 64 was known to need beyond v3 when these tests were
# written (64.7 arc length, `θ`). Kept as a regression floor -- if the audit
# stops reporting it, the audit has broken, not the curriculum.
THETA_FULL_ID = 33447


def _stage64_closure_map(base_tokenizer, tmp_path: Path) -> Path:
    """v3 extended by exactly what the audit says stage 64 is missing.

    Was hardcoded to append `θ` alone. That froze a 2026-era snapshot of band
    64: the band has since grown 64.2/64.3/64.11/64.12 content and now needs 9
    tokens (`ᵀ`'s byte fragment, ` name`, `project`, and four nested-paren
    clusters like `))+` from homogeneous-coordinate expressions -- all real
    stage-64 text, verified by decoding each id and locating it in its emitting
    sample. Feeding the audit's own contexts back in makes this a genuine
    closure test ("extend by what is missing, then nothing is missing") instead
    of a literal that rots on the next band-64 edit.
    """
    audit = _stage64_audit(base_tokenizer, "data/vocab_map/v3")
    # `snippet or text`, mirroring `runtime_resolver._texts_for_missing_contexts`.
    # NEVER rebuild a token set from `context.text`: that field is
    # `decode([full_id])`, which does not round-trip for byte-fragment tokens --
    # id 246 (half of `ᵀ`) decodes to U+FFFD and re-encodes to 8448, so a
    # text-driven append would add the wrong token and leave the real gap open.
    result = append_texts_to_vocab_map(
        tokenizer=base_tokenizer,
        map_dir="data/vocab_map/v3",
        out_dir=tmp_path / "v3_stage64_closure",
        texts=[context.snippet or context.text for context in audit.missing_contexts],
        reason="test append-only Stage 64 closure map",
    )
    assert {info.full_id for info in result.appended} == set(audit.missing_full_ids)
    return result.out_dir


def test_append_only_prefix_passes_for_exact_prefix(tmp_path):
    old = _write_map(tmp_path / "old", [0, 3, 5])
    new = _write_map(tmp_path / "new", [0, 3, 5, 2])

    report = check_append_only_prefix(old, new)

    assert report.ok
    assert report.old_compact_vocab_size == 3
    assert report.new_compact_vocab_size == 4
    assert report.appended_full_ids == (2,)
    assert report.errors == ()
    assert require_append_only_prefix(old, new).ok


def test_append_only_prefix_rejects_compact_prefix_mismatch(tmp_path):
    old = _write_map(tmp_path / "old", [0, 3, 5])
    new = _write_map(tmp_path / "new", [0, 5, 3, 2])

    report = check_append_only_prefix(old, new)

    assert not report.ok
    assert any("compact_to_full prefix mismatch" in error for error in report.errors)
    with pytest.raises(ValueError, match="append-only compatible"):
        require_append_only_prefix(old, new)


def test_stage64_audit_against_v3_reports_only_genuinely_missing_tokens(base_tokenizer):
    """Every id the audit reports must really be stage-64 text absent from v3.

    This used to assert `missing_full_ids == (33447,)`. That is a snapshot, not
    a contract: any legitimate edit to band 64 breaks it, and re-pinning the
    tuple would only defer the same breakage. What actually protects training is
    that the audit reports *real* gaps -- a false positive would append junk to
    the compact vocab, and a false negative would let a stage emit a token the
    map cannot represent. Both directions are asserted below.
    """
    _require_stage64()
    from olympiad_data.vocab import load_vocab_map

    report = _stage64_audit(base_tokenizer, "data/vocab_map/v3")
    vocab_map = load_vocab_map("data/vocab_map/v3")

    assert report.failed_generations == ()
    assert report.missing_full_ids, "band 64 has outgrown v3; expected a non-empty gap"
    assert THETA_FULL_ID in report.missing_full_ids, (
        "θ (64.7 arc length) is the originally-known gap; losing it means the "
        "audit stopped seeing stage-64 text, not that the gap closed"
    )

    # No false positives: each reported id is genuinely unmapped in v3.
    for full_id in report.missing_full_ids:
        assert int(vocab_map.full_to_compact[full_id]) < 0, (
            f"id {full_id} ({base_tokenizer.decode([full_id])!r}) is reported "
            f"missing but IS present in v3"
        )

    # Every reported id is evidenced, and the evidence actually contains it --
    # a context whose text does not tokenize to the id would mean the audit is
    # attributing tokens to the wrong sample.
    assert {c.full_id for c in report.missing_contexts} == set(report.missing_full_ids)
    # Assert on `snippet`, the field the resolver actually feeds back into the
    # append API. `context.text` is `decode([full_id])` and is deliberately NOT
    # asserted here: it does not round-trip for byte-fragment tokens (246, half
    # of `ᵀ`, decodes to U+FFFD and re-encodes to 8448).
    for context in report.missing_contexts:
        assert context.snippet
        assert context.stage.startswith("64.")
        assert context.full_id in set(base_tokenizer(context.snippet)["input_ids"]), (
            f"snippet for id {context.full_id} "
            f"({base_tokenizer.decode([context.full_id])!r}) does not contain it, "
            f"so auto-upgrade would append the wrong token: {context.snippet!r}"
        )


def test_stage64_audit_closes_against_a_map_extended_by_its_own_report(base_tokenizer, tmp_path):
    """Extend the map by exactly what the audit reported; nothing may remain.

    This is the property the hardcoded theta map was standing in for, and it is
    strictly stronger: it holds for whatever band 64 emits today rather than for
    one token someone wrote down once. A gap that survives its own repair would
    mean the audit under-reports -- the failure mode that ends in a training-time
    OOV.
    """
    _require_stage64()
    closure_map = _stage64_closure_map(base_tokenizer, tmp_path)

    report = _stage64_audit(base_tokenizer, closure_map)

    assert report.failed_generations == ()
    assert report.missing_full_ids == ()
    assert report.stage_to_missing_ids == {}
    assert report.missing_contexts == ()


def test_resolve_runtime_vocab_map_writes_append_only_child_for_missing_stage64_token(base_tokenizer, tmp_path):
    _require_stage64()

    result = resolve_runtime_vocab_map(
        tokenizer=base_tokenizer,
        source_map_dir="data/vocab_map/v3",
        formatter=base_tokenizer._test_formatter,
        stage_ids=[64],
        auto_upgrade=True,
        auto_map_root=tmp_path / "auto",
        samples_per_problem_type=1,
        default_generation_samples=1,
        seed=64_000,
    )

    assert result.changed
    assert result.source_map_dir == Path("data/vocab_map/v3")
    assert result.target_map_dir != result.source_map_dir
    assert result.append_result is not None
    # Was pinned to `[(33447, "θ")]`. The contract is not *which* tokens get
    # appended -- band 64 may legitimately gain more -- it is that auto-upgrade
    # appends exactly the set the audit found, grows the vocab by exactly that
    # many, and stays append-only so existing embeddings keep their indices.
    appended_ids = {info.full_id for info in result.append_result.appended}
    assert appended_ids == set(result.audit.missing_full_ids)
    assert THETA_FULL_ID in appended_ids
    assert result.target_compact_vocab_size == (
        result.source_compact_vocab_size + len(appended_ids)
    )
    assert require_append_only_prefix(result.source_map_dir, result.target_map_dir).ok

    second = resolve_runtime_vocab_map(
        tokenizer=base_tokenizer,
        source_map_dir=result.target_map_dir,
        formatter=base_tokenizer._test_formatter,
        stage_ids=[64],
        auto_upgrade=True,
        auto_map_root=tmp_path / "auto",
        samples_per_problem_type=1,
        default_generation_samples=1,
        seed=64_000,
    )
    assert not second.changed
    assert second.audit.missing_full_ids == ()


def test_resolve_runtime_vocab_map_fails_closed_when_auto_upgrade_disabled(base_tokenizer):
    _require_stage64()

    with pytest.raises(RuntimeError, match="auto-upgrade is disabled"):
        resolve_runtime_vocab_map(
            tokenizer=base_tokenizer,
            source_map_dir="data/vocab_map/v3",
            formatter=base_tokenizer._test_formatter,
            stage_ids=[64],
            auto_upgrade=False,
            samples_per_problem_type=1,
            default_generation_samples=1,
            seed=64_000,
        )


def test_resolve_runtime_vocab_map_covers_optimization_stages(base_tokenizer, tmp_path):
    import olympiad_data.generators  # noqa: F401
    from olympiad_data.generators.registry import GeneratorRegistry

    source_map = Path("data/vocab_map/v3")
    if not source_map.exists():
        pytest.skip("data/vocab_map/v3 is required for optimization runtime vocab coverage")
    if not GeneratorRegistry.for_stage("65.1", instantiate=False):
        pytest.skip("current repo state has no registered Stage 65 generators")

    result = resolve_runtime_vocab_map(
        tokenizer=base_tokenizer,
        source_map_dir=source_map,
        formatter=base_tokenizer._test_formatter,
        stage_ids=[65, 66, 67, 68, 69, 70],
        auto_upgrade=True,
        auto_map_root=tmp_path / "auto",
        samples_per_problem_type=8,
        default_generation_samples=8,
        seed=123,
    )

    assert result.changed
    assert result.audit.failed_generations == ()
    # Intent: stages 65-70 introduce a *substantial* block of tokens absent from
    # v3, so runtime resolution is genuinely load-bearing here (not a no-op that
    # happens to append one glyph). The exact count legitimately drifts DOWNWARD
    # as trace quality improves: converting a prose line to pure notation retires
    # whole English tokens. Measured 2026-07-25, the constrained-discrete ledger
    # rewrite took this 86 -> 79 by retiring 'components', 'mask', 'assign',
    # 'skip', 'pick', 'best', 'take', 'neighbor', 'costs', 'ties', 'cuts' -- all
    # English words that never belonged in a trace. Keep the bound loose enough
    # to tolerate that churn and tight enough to still mean something.
    assert len(result.audit.missing_full_ids) >= 50
    assert result.append_result is not None
    assert result.target_compact_vocab_size > result.source_compact_vocab_size
    assert require_append_only_prefix(result.source_map_dir, result.target_map_dir).ok

    second = resolve_runtime_vocab_map(
        tokenizer=base_tokenizer,
        source_map_dir=result.target_map_dir,
        formatter=base_tokenizer._test_formatter,
        stage_ids=[65, 66, 67, 68, 69, 70],
        auto_upgrade=True,
        auto_map_root=tmp_path / "auto",
        samples_per_problem_type=8,
        default_generation_samples=8,
        seed=123,
    )
    assert not second.changed
    assert second.audit.failed_generations == ()
    assert second.audit.missing_full_ids == ()
