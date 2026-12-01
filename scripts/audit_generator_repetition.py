#!/usr/bin/env python3
"""Read-only generator-repetition audit — Hydra entry point.

Enumerates the actual production generator surface (composed curriculum +
``GeneratorRegistry``), deterministically samples every declared problem type
plus an unforced mixture, runs the repetition/leakage detectors over the raw
and formatted lanes, writes machine-readable + human reports, logs everything
to W&B, and exits nonzero when the configured severity gate is exceeded.

This script does NOT modify any generator. Run from the repo root:

    python scripts/audit_generator_repetition.py
    python scripts/audit_generator_repetition.py curriculum.stages='[5.5.1,5.5.2]' wandb.mode=offline
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import hydra
from omegaconf import DictConfig, OmegaConf

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import olympiad_data.generators  # noqa: E402,F401  (registration side effects)
from olympiad_data.audit.generator_repetition import (  # noqa: E402
    AuditConfig,
    ContractRule,
    build_work_units,
    compose_production_surface,
    run_audit,
)
from olympiad_data.audit.reporting import (  # noqa: E402
    build_summary,
    finding_to_dict,
    render_markdown,
)


def _build_audit_config(cfg: DictConfig) -> AuditConfig:
    rules = tuple(
        ContractRule(
            type_pattern=str(r.type_pattern),
            lane=str(r.get("lane", "raw")),
            forbid_regex=(str(r.forbid_regex) if r.get("forbid_regex") is not None else None),
            require_regex=(str(r.require_regex) if r.get("require_regex") is not None else None),
            description=str(r.get("description", "")),
        )
        for r in cfg.detectors.get("contract_rules", []) or []
    )
    return AuditConfig(
        seed=int(cfg.seed),
        difficulty=float(cfg.difficulty),
        samples_per_problem_type=int(cfg.sampling.samples_per_problem_type),
        mixture_samples_per_generator=int(cfg.sampling.mixture_samples_per_generator),
        certify=bool(cfg.sampling.certify),
        use_z3=bool(cfg.sampling.use_z3),
        certify_policy=str(cfg.sampling.certify_policy),
        certify_samples_per_surface=int(cfg.sampling.certify_samples_per_surface),
        min_unique_question_ratio=float(cfg.detectors.min_unique_question_ratio),
        min_unique_trace_ratio=float(cfg.detectors.min_unique_trace_ratio),
        max_dominant_template_frac=float(cfg.detectors.max_dominant_template_frac),
        report_normalized=bool(cfg.detectors.report_normalized),
        report_noops=bool(cfg.detectors.report_noops),
        contract_rules=rules,
        min_steps_default=int(cfg.step_count.min_steps_default),
        max_steps_default=int(cfg.step_count.max_steps_default),
        lanes=tuple(str(x) for x in cfg.detectors.lanes),
    )


def _resolve_output_dir(cfg: DictConfig) -> Path:
    if cfg.output.get("dir"):
        out = Path(str(cfg.output.dir))
    else:
        stamp = datetime.now().strftime("%m-%d-%Y")
        out = REPO_ROOT / "ignored" / "generator-repetition-audit" / stamp
    if not out.is_absolute():
        out = REPO_ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    return out


@hydra.main(config_path="../configs/audit", config_name="generator_repetition", version_base=None)
def main(cfg: DictConfig) -> None:
    started = time.time()
    audit_cfg = _build_audit_config(cfg)

    # ---- enumerate the production surface (+ exclusions) ------------------- #
    exclusions = None
    if cfg.curriculum.get("stages"):
        stages = [str(s) for s in cfg.curriculum.stages]
        print(f"[audit] stage override: {len(stages)} stages", file=sys.stderr)
    else:
        curriculum_config = REPO_ROOT / str(cfg.curriculum.config)
        config_root = REPO_ROOT / str(cfg.curriculum.config_root)
        stages, exclusions = compose_production_surface(curriculum_config, config_root)
        print(
            f"[audit] composed production surface: {len(stages)} stages "
            f"({len(exclusions.deprecated_stages)} deprecated, "
            f"{len(exclusions.registered_not_in_production)} registered-not-in-prod)",
            file=sys.stderr,
        )

    units = build_work_units(stages, audit_cfg)
    print(f"[audit] {len(units)} work units across {len(stages)} stages", file=sys.stderr)

    # ---- W&B init with the FULL resolved config --------------------------- #
    wandb_run = None
    wb = cfg.wandb
    if bool(wb.enabled) and str(wb.mode) != "disabled":
        import wandb

        full_config = OmegaConf.to_container(cfg, resolve=True)
        full_config["_effective_audit_config"] = asdict(audit_cfg)
        wandb_run = wandb.init(
            project=str(wb.project),
            entity=(str(wb.entity) if wb.get("entity") else None),
            name=(str(wb.run_name) if wb.get("run_name") else None),
            mode=str(wb.mode),
            tags=list(wb.tags),
            config=full_config,
        )

    # ---- run ----------------------------------------------------------------- #
    def _progress(done: int, total: int) -> None:
        if done == total or done % 100 == 0:
            print(f"[audit] {done}/{total} work units", file=sys.stderr)

    findings, stats = run_audit(
        units, audit_cfg, num_workers=int(cfg.parallel.num_workers), progress=_progress
    )

    runtime = round(time.time() - started, 2)
    meta = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "runtime_seconds": runtime,
        "num_workers": int(cfg.parallel.num_workers),
        "stage_override": bool(cfg.curriculum.get("stages")),
    }
    summary = build_summary(
        findings=findings,
        stats=stats,
        units=units,
        exclusions=exclusions,
        cfg=audit_cfg,
        meta=meta,
        fail_on_severity=str(cfg.thresholds.fail_on_severity),
        max_findings_at_or_above=int(cfg.thresholds.max_findings_at_or_above),
    )

    # ---- write outputs ------------------------------------------------------- #
    out_dir = _resolve_output_dir(cfg)
    summary_path = out_dir / str(cfg.output.json_summary)
    findings_path = out_dir / str(cfg.output.jsonl_findings)
    report_path = out_dir / str(cfg.output.markdown_report)

    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=False), encoding="utf-8")
    with findings_path.open("w", encoding="utf-8") as handle:
        for f in findings:
            handle.write(json.dumps(finding_to_dict(f)) + "\n")
    report_path.write_text(
        render_markdown(summary, findings, top_n=int(cfg.output.markdown_top_n)),
        encoding="utf-8",
    )

    # ---- W&B summary metrics + artifacts ------------------------------------ #
    if wandb_run is not None:
        import wandb

        sev = summary["totals"]["by_severity"]
        cov = summary["coverage"]
        cert = summary["certification"]
        gate = summary["gate"]
        wandb_run.summary.update(
            {
                "runtime_seconds": runtime,
                "stages_audited": cov["stages_audited"],
                "generators_audited": cov["generators_audited"],
                "problem_type_surfaces": cov["problem_type_surfaces"],
                "samples_generated": cov["samples_generated"],
                "generation_errors": cov["generation_errors"],
                "format_errors": cov["format_errors"],
                "findings_total": summary["totals"]["findings"],
                "findings_critical": sev.get("CRITICAL", 0),
                "findings_high": sev.get("HIGH", 0),
                "findings_medium": sev.get("MEDIUM", 0),
                "findings_low": sev.get("LOW", 0),
                "findings_info": sev.get("INFO", 0),
                "cert_attempted": cert["attempted"],
                "cert_accepted": cert["accepted"],
                "cert_rejected": cert["rejected"],
                "gate_triggered": gate["triggered"],
                "gate_count_at_or_above": gate["count_at_or_above"],
            }
        )
        for detector, count in summary["totals"]["by_detector"].items():
            wandb_run.summary[f"detector/{detector}"] = count
        artifact = wandb.Artifact("generator_repetition_audit", type="audit")
        artifact.add_file(str(summary_path))
        artifact.add_file(str(findings_path))
        artifact.add_file(str(report_path))
        wandb_run.log_artifact(artifact)
        wandb_run.finish()

    # ---- console summary + exit code ---------------------------------------- #
    sev = summary["totals"]["by_severity"]
    print(
        f"[audit] DONE in {runtime}s — {summary['totals']['findings']} findings "
        f"(CRIT {sev.get('CRITICAL',0)} / HIGH {sev.get('HIGH',0)} / MED {sev.get('MEDIUM',0)} "
        f"/ LOW {sev.get('LOW',0)} / INFO {sev.get('INFO',0)})",
        file=sys.stderr,
    )
    print(f"[audit] outputs: {out_dir}", file=sys.stderr)
    gate = summary["gate"]
    if gate["triggered"]:
        print(
            f"[audit] GATE FAILED: {gate['count_at_or_above']} finding(s) at/above "
            f"{gate['fail_on_severity']} (allowed {gate['max_findings_at_or_above']})",
            file=sys.stderr,
        )
        sys.exit(1)
    print("[audit] GATE PASSED", file=sys.stderr)
    sys.exit(0)


if __name__ == "__main__":
    main()
