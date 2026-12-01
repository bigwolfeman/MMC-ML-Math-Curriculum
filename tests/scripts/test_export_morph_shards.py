from types import SimpleNamespace

from scripts.export_morph_shards import _make_doc, _mark_underfilled_stages


def test_rejected_certification_never_reaches_surface_or_tokenizer(monkeypatch):
    report = SimpleNamespace(
        accepted=False,
        achieved_level=SimpleNamespace(value="C0"),
        required_level=SimpleNamespace(value="C1"),
        policy_name="olympiad_certified",
        checks=[SimpleNamespace(id="trace_shape", status=SimpleNamespace(value="refuted"))],
    )
    monkeypatch.setattr(
        "olympiad_data.certification.build_certification_report",
        lambda problem, policy: report,
    )
    problem = SimpleNamespace(problem_type="broken_fixture")
    generator = SimpleNamespace(generate=lambda **kwargs: problem)

    result = _make_doc(
        manager=SimpleNamespace(),
        generators=[generator],
        stage_id="11.1",
        doc_idx=0,
        base_seed=42,
        difficulty=1.0,
        mx=None,
        mn=None,
        max_seq_len=512,
        certification_policy="olympiad_certified",
    )

    assert result["certification_rejected"] is True
    assert result["problem_type"] == "broken_fixture"
    assert result["certification"]["nonverified_checks"] == ["trace_shape:refuted"]


def test_underfilled_certified_stage_is_a_hard_failure():
    failed = {}
    _mark_underfilled_stages(
        ["11.1"],
        {"11.1": {"candidate_docs": 100, "shard_docs": 97}},
        failed,
        requested_docs=100,
    )

    assert failed == {
        "11.1": "certified shard underfilled: 97/100 accepted from 100 candidates"
    }


def test_full_certified_stage_remains_clean():
    failed = {}
    _mark_underfilled_stages(
        ["11.1"],
        {"11.1": {"candidate_docs": 100, "shard_docs": 100}},
        failed,
        requested_docs=100,
    )

    assert failed == {}
