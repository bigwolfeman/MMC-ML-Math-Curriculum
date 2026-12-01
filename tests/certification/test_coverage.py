import pytest

from olympiad_data.certification.coverage import audit_certification_coverage


def test_coverage_gate_accepts_repaired_stages_and_reports_exact_count():
    report = audit_certification_coverage(
        ("10.11", "10.12", "10.13", "20.7", "63.1"),
        seeds_per_problem_type=1,
    )
    assert report.complete
    assert report.accepted == report.attempted == 38


def test_coverage_gate_fails_closed_on_missing_stage():
    report = audit_certification_coverage(("999.1",))
    assert report.rejected == 1
    with pytest.raises(RuntimeError, match="999.1=1"):
        report.raise_for_incomplete()
