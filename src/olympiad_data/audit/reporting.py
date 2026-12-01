#!/usr/bin/env python3
"""Serialisation, summary rollups, and Markdown rendering for the audit.

Kept separate from the engine so the runner has no I/O or presentation
concerns.  ``build_summary`` produces the machine-readable JSON payload;
``render_markdown`` renders the human report; ``finding_to_dict`` is the
canonical JSONL row.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Sequence

from olympiad_data.audit.detectors import SEVERITY_ORDER, Finding
from olympiad_data.audit.generator_repetition import AuditConfig, ExclusionReport, WorkUnit
from olympiad_data.vocab.runtime_resolver import _stage_sort_key

SEVERITIES = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]


def finding_to_dict(f: Finding) -> dict:
    """One JSONL row.  Tuples become lists; nothing is dropped."""

    return {
        "detector": f.detector,
        "severity": f.severity,
        "lane": f.lane,
        "stage": f.stage,
        "generator": f.generator,
        "generation_path": f.generation_path,
        "requested_type": f.requested_type,
        "produced_type": f.produced_type,
        "message": f.message,
        "repetition_rate": f.repetition_rate,
        "sample_indices": list(f.sample_indices),
        "line_indices": list(f.line_indices),
        "seeds": list(f.seeds),
        "sample_text": f.sample_text,
        "kind": f.kind,
        "extra": f.extra,
    }


def _severity_counts(findings: Sequence[Finding]) -> dict:
    counts = {sev: 0 for sev in SEVERITIES}
    for f in findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    return counts


def gate_status(findings: Sequence[Finding], fail_on_severity: str, max_at_or_above: int) -> dict:
    threshold = SEVERITY_ORDER.get(fail_on_severity, SEVERITY_ORDER["CRITICAL"])
    at_or_above = [f for f in findings if f.severity_rank >= threshold]
    triggered = len(at_or_above) > max_at_or_above
    return {
        "fail_on_severity": fail_on_severity,
        "max_findings_at_or_above": max_at_or_above,
        "count_at_or_above": len(at_or_above),
        "triggered": triggered,
    }


def build_summary(
    *,
    findings: Sequence[Finding],
    stats: Sequence[dict],
    units: Sequence[WorkUnit],
    exclusions: ExclusionReport | None,
    cfg: AuditConfig,
    meta: dict,
    fail_on_severity: str,
    max_findings_at_or_above: int,
) -> dict:
    stages = sorted({u.stage for u in units}, key=_stage_sort_key)
    generators = {(u.stage, u.generator) for u in units}
    forced_units = [u for u in units if u.generation_path == "problem_type"]
    samples_planned = sum(u.n_samples for u in units)
    samples_generated = sum(s.get("n_samples", 0) for s in stats)
    gen_errors = sum(s.get("n_errors", 0) for s in stats)
    fmt_errors = sum(s.get("n_format_errors", 0) for s in stats)

    cert_attempted = sum(s.get("cert", {}).get("attempted", 0) for s in stats)
    cert_accepted = sum(s.get("cert", {}).get("accepted", 0) for s in stats)
    cert_rejected = sum(s.get("cert", {}).get("rejected", 0) for s in stats)
    cert_levels: dict[str, int] = {}
    for s in stats:
        for lvl, c in s.get("cert", {}).get("levels", {}).items():
            cert_levels[lvl] = cert_levels.get(lvl, 0) + c

    by_detector: dict[str, int] = {}
    for f in findings:
        by_detector[f.detector] = by_detector.get(f.detector, 0) + 1

    # worst stages by (critical, high, medium...) lexicographic finding load
    per_stage: dict[str, dict[str, int]] = {}
    for f in findings:
        per_stage.setdefault(f.stage, {sev: 0 for sev in SEVERITIES})[f.severity] += 1
    worst_stages = sorted(
        (
            {
                "stage": stage,
                "total": sum(c.values()),
                **c,
            }
            for stage, c in per_stage.items()
        ),
        key=lambda d: tuple(-d[sev] for sev in SEVERITIES),
    )

    return {
        "meta": meta,
        "config": asdict(cfg),
        "coverage": {
            "stages_audited": len(stages),
            "generators_audited": len(generators),
            "problem_type_surfaces": len(forced_units),
            "mixture_surfaces": len(units) - len(forced_units),
            "work_units": len(units),
            "samples_planned": samples_planned,
            "samples_generated": samples_generated,
            "generation_errors": gen_errors,
            "format_errors": fmt_errors,
        },
        "exclusions": exclusions.to_dict() if exclusions else None,
        "totals": {
            "findings": len(findings),
            "by_severity": _severity_counts(findings),
            "by_detector": dict(sorted(by_detector.items(), key=lambda kv: -kv[1])),
        },
        "certification": {
            "attempted": cert_attempted,
            "accepted": cert_accepted,
            "rejected": cert_rejected,
            "levels": cert_levels,
        },
        "gate": gate_status(findings, fail_on_severity, max_findings_at_or_above),
        "worst_stages": worst_stages[:25],
    }


def render_markdown(summary: dict, findings: Sequence[Finding], top_n: int = 60) -> str:
    cov = summary["coverage"]
    tot = summary["totals"]
    gate = summary["gate"]
    cert = summary["certification"]
    meta = summary["meta"]
    lines: list[str] = []
    lines.append("# Generator-Repetition Audit")
    lines.append("")
    lines.append(f"- **Timestamp:** {meta.get('timestamp')}")
    lines.append(f"- **Runtime:** {meta.get('runtime_seconds')}s  ·  **workers:** {meta.get('num_workers')}")
    lines.append(f"- **Base seed:** {summary['config'].get('seed')}  ·  **difficulty:** {summary['config'].get('difficulty')}")
    lines.append(
        f"- **Coverage:** {cov['stages_audited']} stages · {cov['generators_audited']} generators · "
        f"{cov['problem_type_surfaces']} problem-type surfaces · {cov['samples_generated']} samples"
    )
    lines.append(
        f"- **Certification:** {cert['accepted']}/{cert['attempted']} accepted, "
        f"{cert['rejected']} rejected  ·  levels {cert['levels']}"
    )
    gate_word = "🔴 FAIL" if gate["triggered"] else "🟢 PASS"
    lines.append(
        f"- **Gate:** {gate_word} — {gate['count_at_or_above']} finding(s) at/above "
        f"`{gate['fail_on_severity']}` (allowed {gate['max_findings_at_or_above']})"
    )
    lines.append("")
    lines.append("## Findings by severity")
    lines.append("")
    lines.append("| Severity | Count |")
    lines.append("|---|---|")
    for sev in SEVERITIES:
        lines.append(f"| {sev} | {tot['by_severity'].get(sev, 0)} |")
    lines.append(f"| **Total** | **{tot['findings']}** |")
    lines.append("")
    lines.append("## Findings by detector")
    lines.append("")
    lines.append("| Detector | Count |")
    lines.append("|---|---|")
    for detector, count in tot["by_detector"].items():
        lines.append(f"| `{detector}` | {count} |")
    lines.append("")

    if summary.get("exclusions"):
        ex = summary["exclusions"]
        lines.append("## Exclusions (reported, not silently skipped)")
        lines.append("")
        lines.append(f"- **Curriculum config:** `{ex['curriculum_config']}`")
        lines.append(f"- **Bundle / aggregate stages:** {ex['bundle_stages']}")
        lines.append(f"- **Reserved skeleton parents:** {ex['reserved_skeleton_stages']}")
        lines.append(f"- **Deprecated stages ({len(ex['deprecated_stages'])}):** {ex['deprecated_stages']}")
        rnp = ex["registered_not_in_production"]
        lines.append(f"- **Registered but not in production ({len(rnp)}):** "
                     f"{rnp[:40]}{' …' if len(rnp) > 40 else ''}")
        lines.append("")

    lines.append("## Worst stages")
    lines.append("")
    lines.append("| Stage | CRITICAL | HIGH | MEDIUM | LOW | INFO | Total |")
    lines.append("|---|---|---|---|---|---|---|")
    for ws in summary["worst_stages"]:
        lines.append(
            f"| {ws['stage']} | {ws['CRITICAL']} | {ws['HIGH']} | {ws['MEDIUM']} | "
            f"{ws['LOW']} | {ws['INFO']} | {ws['total']} |"
        )
    lines.append("")

    ranked = sorted(
        findings,
        key=lambda f: (-f.severity_rank, -(f.repetition_rate or 0.0), f.stage, f.detector),
    )
    lines.append(f"## Top {min(top_n, len(ranked))} findings (severity, then repetition rate)")
    lines.append("")
    for f in ranked[:top_n]:
        rate = f"{f.repetition_rate:.2f}" if f.repetition_rate is not None else "—"
        rt = f.requested_type or ("<mixture>" if f.generation_path == "mixture" else "—")
        lines.append(
            f"### [{f.severity}] `{f.detector}` — stage {f.stage} · `{f.generator}` "
            f"({f.lane} lane, type {rt}, rate {rate})"
        )
        lines.append("")
        lines.append(f"{f.message}")
        if f.sample_text:
            snippet = f.sample_text.replace("\n", " ⏎ ")
            if len(snippet) > 300:
                snippet = snippet[:300] + " …"
            lines.append("")
            lines.append(f"> `{snippet}`")
        lines.append("")
    return "\n".join(lines)
