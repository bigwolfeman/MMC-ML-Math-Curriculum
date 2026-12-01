#!/usr/bin/env python3
"""Audit effective trace diversity for curriculum generators.

The audit deliberately undercounts numeric-only variation. It normalizes
questions and traces, then reports repeated frames, repeated trace skeletons,
semantic branch proxies, and edge/magnitude coverage.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import olympiad_data.generators  # noqa: F401 - populate registry
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.runs.schema import CheckpointStrategy, CompletionCriteria, RunConfig, StageSpec


NUMBER_RE = re.compile(r"(?<![A-Za-z])[-+]?\d[\d,]*(?:\.\d+)?(?:/\d[\d,]*)?")
SINGLE_VAR_RE = re.compile(r"\b[a-zA-Z]\b")
SPACE_RE = re.compile(r"\s+")
STRATEGY_EQUALS_RE = re.compile(r"\bstrategy\s*=", re.IGNORECASE)
RECOGNIZE_STRATEGY_RE = re.compile(r"\brecognize\s*:\s*strategy\b", re.IGNORECASE)
STRATEGY_VALUE_RE = re.compile(r"\bstrategy\s*=\s*([A-Za-z][A-Za-z0-9_-]*)", re.IGNORECASE)
BRANCH_EQUALS_RE = re.compile(r"\bbranch\s*=", re.IGNORECASE)
CONTROL_METADATA_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("trace_lane_equals", re.compile(r"\blane\s*=", re.IGNORECASE)),
    ("trace_route_equals", re.compile(r"\broute\s*=", re.IGNORECASE)),
    ("trace_stage_equals", re.compile(r"\bstage\s*=", re.IGNORECASE)),
    ("trace_selected_equals", re.compile(r"\bselected\s*=", re.IGNORECASE)),
    ("trace_choose_strategy", re.compile(r"\bchoose_strategy\s*:", re.IGNORECASE)),
    ("trace_reject_invalid_lane", re.compile(r"\breject-invalid\s+lane\b", re.IGNORECASE)),
    ("trace_recognition_signal", re.compile(r"\brecognition_signal\s*\(", re.IGNORECASE)),
    ("trace_matched_key", re.compile(r"\bmatched_key\s*=", re.IGNORECASE)),
)

BRANCH_KEYWORDS = {
    "zero": ("zero",),
    "one": ("one",),
    "negative": ("negative", "-#"),
    "boundary": ("boundary", "edge", "limit", "near"),
    "reject": ("reject", "invalid", "undefined", "forbidden", "fails", "impossible"),
    "equality": ("equality", "equal", "attained"),
    "case_split": ("case", "branch", "split"),
    "precondition": ("precondition", "domain", "nonzero", "nonnegative"),
    "construct": ("construct", "witness"),
    "bijection": ("bijection", "inverse map", "forward map"),
    "invariant": ("invariant", "parity"),
    "graph": ("graph", "degree", "hall", "tree", "cycle", "matching"),
    "geometry": ("cyclic", "tangent", "parallel", "angle", "circle"),
    "formal": ("lemma", "depends_on", "verified_by", "theorem"),
}

BOUNDARY_NUMBERS = {0, 1, -1, 2, 9, 10, 11, 99, 100, 101, 999, 1000, 1001, 9999, 10000}


@dataclass
class SampleSummary:
    stage: str
    generator: str
    seed: int
    problem_type: str
    question: str
    question_frame: str
    answer: str
    trace_ops: list[str]
    trace_signature: str
    branch_signature: str
    edge_tags: list[str]
    magnitude_tags: list[str]
    step_count: int
    error: str | None = None
    strategy_leaks: list[str] = field(default_factory=list)
    trace_policy_leaks: list[str] = field(default_factory=list)


def normalize_text(text: str, *, replace_vars: bool = False) -> str:
    """Normalize text so raw parameters do not count as diversity."""
    text = NUMBER_RE.sub("#", text)
    if replace_vars:
        text = SINGLE_VAR_RE.sub("v", text)
    text = text.replace("\\,", "")
    text = SPACE_RE.sub(" ", text).strip()
    return text


def extract_numbers(text: str) -> list[int]:
    values: list[int] = []
    for match in NUMBER_RE.finditer(text.replace(",", "")):
        raw = match.group(0).replace(",", "")
        try:
            if "/" in raw:
                num, den = raw.split("/", 1)
                values.append(int(num))
                values.append(int(den))
            else:
                values.append(int(float(raw)))
        except ValueError:
            continue
    return values


def infer_edge_tags(text: str, numbers: Iterable[int]) -> list[str]:
    lower = text.lower()
    tags: set[str] = set()
    number_set = set(numbers)
    if 0 in number_set:
        tags.add("zero")
    if 1 in number_set:
        tags.add("one")
    if -1 in number_set:
        tags.add("minus_one")
    if number_set & BOUNDARY_NUMBERS:
        tags.add("boundary_number")
    for tag, needles in BRANCH_KEYWORDS.items():
        if any(needle in lower for needle in needles):
            tags.add(tag)
    return sorted(tags)


def infer_magnitude_tags(numbers: Iterable[int]) -> list[str]:
    values = [abs(n) for n in numbers]
    if not values:
        return ["no_numbers"]
    max_value = max(values)
    tags = []
    if 0 in values:
        tags.append("has_zero")
    if max_value <= 10:
        tags.append("small")
    elif max_value <= 100:
        tags.append("medium")
    elif max_value <= 10_000:
        tags.append("large")
    else:
        tags.append("huge")
    if any(v in {9, 10, 99, 100, 999, 1000, 9999, 10000} for v in values):
        tags.append("power10_boundary")
    return tags


def trace_signature(problem: Any) -> tuple[list[str], str, str, list[str], list[str]]:
    pieces: list[str] = []
    ops: list[str] = []
    full_text_parts = [getattr(problem, "question_template", "")]
    for step in getattr(problem, "steps", ()) or ():
        op = str(getattr(step, "operation", None) or "step")
        content = str(getattr(step, "content", ""))
        ops.append(op)
        pieces.append(f"{op}:{normalize_text(content, replace_vars=True)}")
        full_text_parts.append(content)
    full_text = "\n".join(full_text_parts)
    normalized_trace = "|".join(pieces)
    branch_tags = infer_edge_tags(full_text, extract_numbers(full_text))
    if branch_tags:
        branch = "+".join(branch_tags)
    elif ops:
        branch = "ops:" + ">".join(ops[:6])
    else:
        branch = "no_steps"
    numbers = extract_numbers(full_text)
    return ops, normalized_trace, branch, infer_edge_tags(full_text, numbers), infer_magnitude_tags(numbers)


def _label_in_text(text: str, label: str) -> bool:
    label = label.strip().lower()
    if len(label) < 4:
        return False
    normalized_text = text.lower()
    candidates = {label, label.replace("_", " "), label.replace("-", " ")}
    for candidate in candidates:
        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(candidate)}(?![A-Za-z0-9_])", normalized_text):
            return True
    return False


def detect_strategy_leaks(
    *,
    question: str,
    trace_texts: Iterable[str],
    strategy_labels: Iterable[str] = (),
) -> list[str]:
    """Return non-fatal strategy leakage warning tags for one sample."""
    warnings: set[str] = set()
    trace_values: set[str] = set()
    for raw in trace_texts:
        text = str(raw)
        if STRATEGY_EQUALS_RE.search(text):
            warnings.add("trace_strategy_equals")
        if RECOGNIZE_STRATEGY_RE.search(text):
            warnings.add("trace_recognize_strategy")
        if BRANCH_EQUALS_RE.search(text):
            warnings.add("trace_branch_equals")
        trace_values.update(match.group(1) for match in STRATEGY_VALUE_RE.finditer(text))

    labels = set(strategy_labels) | trace_values
    for label in labels:
        if _label_in_text(question, label):
            warnings.add(f"question_strategy_label:{label}")

    if STRATEGY_EQUALS_RE.search(question):
        warnings.add("question_strategy_equals")
    if BRANCH_EQUALS_RE.search(question):
        warnings.add("question_branch_equals")
    return sorted(warnings)


def detect_trace_policy_leaks(trace_texts: Iterable[str]) -> list[str]:
    """Return warning tags for trace content that carries generator bookkeeping.

    The audit allows stable mathematical DSL atoms.  It flags control metadata
    that should live in problem metadata or in the question surface instead of
    in the scratchpad target.
    """
    warnings: set[str] = set()
    for raw in trace_texts:
        text = str(raw)
        for tag, pattern in CONTROL_METADATA_PATTERNS:
            if pattern.search(text):
                warnings.add(tag)
    return sorted(warnings)


def call_generate(generator: Any, problem_type: str | None, seed: int) -> Any:
    rng = random.Random(seed)
    random.seed(seed)
    kwargs = {"difficulty": 1.0}
    if problem_type is not None:
        kwargs["problem_type"] = problem_type
    try:
        return generator.generate(**kwargs, _rng=rng)
    except TypeError:
        return generator.generate(**kwargs)


def summarize_problem(stage: str, generator_name: str, problem_type: str | None, seed: int) -> SampleSummary:
    generator = GeneratorRegistry.get(generator_name)
    try:
        problem = call_generate(generator, problem_type, seed)
        question = str(getattr(problem, "question_template", ""))
        trace_texts = [
            str(getattr(step, "content", ""))
            for step in (getattr(problem, "steps", ()) or ())
        ]
        ops, sig, branch, edge_tags, magnitude_tags = trace_signature(problem)
        resolved_problem_type = str(problem_type or getattr(problem, "problem_type", "default"))
        return SampleSummary(
            stage=stage,
            generator=generator_name,
            seed=seed,
            problem_type=resolved_problem_type,
            question=question,
            question_frame=normalize_text(question, replace_vars=True),
            answer=str(getattr(problem, "answer", "")),
            trace_ops=ops,
            trace_signature=sig,
            branch_signature=f"{resolved_problem_type}|{branch}",
            edge_tags=edge_tags,
            magnitude_tags=magnitude_tags,
            step_count=len(getattr(problem, "steps", ()) or ()),
            strategy_leaks=detect_strategy_leaks(
                question=question,
                trace_texts=trace_texts,
            ),
            trace_policy_leaks=detect_trace_policy_leaks(trace_texts),
        )
    except Exception as exc:  # noqa: BLE001 - audit must report generator failures
        return SampleSummary(
            stage=stage,
            generator=generator_name,
            seed=seed,
            problem_type=str(problem_type or "default"),
            question="",
            question_frame="",
            answer="",
            trace_ops=[],
            trace_signature="",
            branch_signature="error",
            edge_tags=[],
            magnitude_tags=[],
            step_count=0,
            error=f"{type(exc).__name__}: {exc}",
        )


def stage_sort_key(stage_id: str) -> tuple[int, list[int]]:
    parts = [int(p) for p in re.findall(r"\d+", stage_id)]
    return (parts[0] if parts else 999, parts)


def select_stage_ids(parent_stages: list[int] | None) -> list[str]:
    stages = []
    for stage_id, config in SUBSTAGE_CONFIGS.items():
        if parent_stages is not None and config.parent_stage not in parent_stages:
            continue
        stages.append(stage_id)
    return sorted(stages, key=stage_sort_key)


def parse_parent_stages(value: str | None) -> list[int] | None:
    if not value:
        return None
    parents: list[int] = []
    for item in value.split(","):
        item = item.strip()
        if not item:
            continue
        if "-" in item:
            start, end = item.split("-", 1)
            parents.extend(range(int(start), int(end) + 1))
        else:
            parents.append(int(item))
    return sorted(set(parents))


def sample_stage(stage_id: str, samples_per_substage: int, base_seed: int) -> list[SampleSummary]:
    generator_names = GeneratorRegistry.for_stage(stage_id, instantiate=False)
    if not generator_names:
        return [
            SampleSummary(
                stage=stage_id,
                generator="(none)",
                seed=base_seed,
                problem_type="none",
                question="",
                question_frame="",
                answer="",
                trace_ops=[],
                trace_signature="",
                branch_signature="missing_generator",
                edge_tags=[],
                magnitude_tags=[],
                step_count=0,
                error="No registered generator",
            )
        ]

    generator_problem_types: dict[str, list[str | None]] = {}
    for name in generator_names:
        try:
            generator = GeneratorRegistry.get(name)
            problem_types = list(getattr(generator, "problem_types", []) or [])
            generator_problem_types[name] = problem_types or [None]
        except Exception:
            generator_problem_types[name] = [None]

    samples: list[SampleSummary] = []
    for index in range(samples_per_substage):
        generator_name = generator_names[index % len(generator_names)]
        problem_types = generator_problem_types[generator_name]
        problem_type = problem_types[(index // len(generator_names)) % len(problem_types)]
        seed = base_seed + stable_int(f"{stage_id}:{generator_name}:{index}")
        samples.append(summarize_problem(stage_id, generator_name, problem_type, seed))
    return samples


def stable_int(text: str) -> int:
    value = 0
    for char in text:
        value = ((value * 131) + ord(char)) % 2_000_000_000
    return value


def entropy(counter: Counter[str]) -> float:
    total = sum(counter.values())
    if total <= 0:
        return 0.0
    return -sum((count / total) * math.log2(count / total) for count in counter.values())


def metric_row(stage: str, samples: list[SampleSummary]) -> dict[str, Any]:
    good = [sample for sample in samples if sample.error is None]
    errors = [sample for sample in samples if sample.error is not None]
    q = Counter(sample.question_frame for sample in good)
    t = Counter(sample.trace_signature for sample in good)
    b = Counter(sample.branch_signature for sample in good)
    edge = Counter(tag for sample in good for tag in sample.edge_tags)
    mag = Counter(tag for sample in good for tag in sample.magnitude_tags)
    strategy_leaks = Counter(tag for sample in good for tag in sample.strategy_leaks)
    trace_policy_leaks = Counter(tag for sample in good for tag in sample.trace_policy_leaks)
    total = len(good)
    top_q = q.most_common(1)[0][1] / total if total and q else 0.0
    top_t = t.most_common(1)[0][1] / total if total and t else 0.0
    top_b = b.most_common(1)[0][1] / total if total and b else 0.0
    warnings = []
    if errors:
        warnings.append(f"errors={len(errors)}")
    if total and len(q) < min(8, total):
        warnings.append(f"low_question_frames={len(q)}")
    if total and len(t) < min(4, total):
        warnings.append(f"low_trace_signatures={len(t)}")
    if total and len(b) < min(4, total):
        warnings.append(f"low_branch_signatures={len(b)}")
    if top_q > 0.35:
        warnings.append(f"top_question={top_q:.0%}")
    if top_t > 0.40:
        warnings.append(f"top_trace={top_t:.0%}")
    if top_b > 0.60:
        warnings.append(f"top_branch={top_b:.0%}")
    if total and not edge and mag.get("no_numbers", 0) < total:
        warnings.append("no_edge_tags")
    if strategy_leaks:
        warnings.append(f"strategy_leak={sum(strategy_leaks.values())}")
    if trace_policy_leaks:
        warnings.append(f"trace_policy_leak={sum(trace_policy_leaks.values())}")
    return {
        "stage": stage,
        "samples": len(samples),
        "ok_samples": total,
        "errors": len(errors),
        "question_frames": len(q),
        "trace_signatures": len(t),
        "branch_signatures": len(b),
        "top_question_pct": round(top_q, 4),
        "top_trace_pct": round(top_t, 4),
        "top_branch_pct": round(top_b, 4),
        "question_entropy": round(entropy(q), 4),
        "trace_entropy": round(entropy(t), 4),
        "branch_entropy": round(entropy(b), 4),
        "edge_tags": dict(edge.most_common(12)),
        "magnitude_tags": dict(mag.most_common(12)),
        "strategy_leaks": dict(strategy_leaks.most_common(12)),
        "trace_policy_leaks": dict(trace_policy_leaks.most_common(12)),
        "warnings": warnings,
    }


def audit_stage_ids(
    stage_ids: list[str],
    samples_per_substage: int,
    base_seed: int,
) -> tuple[list[SampleSummary], list[dict[str, Any]], dict[str, list[SampleSummary]]]:
    all_records: list[SampleSummary] = []
    metrics: list[dict[str, Any]] = []
    records_by_stage: dict[str, list[SampleSummary]] = {}
    for stage_id in stage_ids:
        records = sample_stage(stage_id, samples_per_substage, base_seed)
        records_by_stage[stage_id] = records
        all_records.extend(records)
        metrics.append(metric_row(stage_id, records))
    return all_records, metrics, records_by_stage


def _unique_stage_ids(stages: Iterable[StageSpec]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for stage in stages:
        for stage_id in list(stage.sample_stages or []) + list(stage.eval_stages or []):
            if stage_id not in seen:
                seen.add(stage_id)
                ordered.append(stage_id)
    return ordered


def audit_bundle_config(
    config: RunConfig,
    samples_per_substage: int,
    base_seed: int,
) -> tuple[list[SampleSummary], list[dict[str, Any]], list[dict[str, Any]]]:
    stage_ids = _unique_stage_ids(config.stages)
    all_records, stage_metrics, records_by_stage = audit_stage_ids(
        stage_ids,
        samples_per_substage,
        base_seed,
    )

    bundle_metrics: list[dict[str, Any]] = []
    for stage in config.stages:
        sample_stages = list(stage.sample_stages or [stage.stage_id])
        eval_stages = list(stage.eval_stages or sample_stages)
        sample_records = [
            record
            for stage_id in sample_stages
            for record in records_by_stage.get(stage_id, [])
        ]
        sample_metrics = metric_row(stage.stage_id, sample_records)
        entry: dict[str, Any] = {
            "bundle": stage.stage_id,
            "description": stage.description,
            "sample_stages": sample_stages,
            "eval_stages": eval_stages,
            "sample_metrics": sample_metrics,
            "eval_metrics": None,
        }
        if eval_stages != sample_stages:
            eval_records = [
                record
                for stage_id in eval_stages
                for record in records_by_stage.get(stage_id, [])
            ]
            entry["eval_metrics"] = metric_row(f"{stage.stage_id}:eval", eval_records)
        bundle_metrics.append(entry)

    return all_records, stage_metrics, bundle_metrics


def write_reports(out_dir: Path, records: list[SampleSummary], metrics: list[dict[str, Any]]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / "samples.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(asdict(record), sort_keys=True) + "\n")

    metrics_path = out_dir / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2, sort_keys=True), encoding="utf-8")

    warning_rows = [row for row in metrics if row["warnings"]]
    warning_rows.sort(
        key=lambda row: (
            -len(row["warnings"]),
            -row["top_trace_pct"],
            row["trace_signatures"],
            row["question_frames"],
        )
    )

    summary_lines = [
        "# Trace Diversity Audit",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        f"Stages audited: {len(metrics)}",
        f"Samples: {len(records)}",
        f"Stages with warnings: {len(warning_rows)}",
        "",
        "## Worst Warnings",
        "",
        "| Stage | Samples | Q Frames | Trace Sigs | Branch Sigs | Top Q | Top Trace | Warnings |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in warning_rows[:80]:
        summary_lines.append(
            f"| {row['stage']} | {row['ok_samples']} | {row['question_frames']} | "
            f"{row['trace_signatures']} | {row['branch_signatures']} | "
            f"{row['top_question_pct']:.0%} | {row['top_trace_pct']:.0%} | "
            f"{', '.join(row['warnings'])} |"
        )
    summary_lines.extend([
        "",
        "## Cleanest Stages",
        "",
        "| Stage | Samples | Q Frames | Trace Sigs | Branch Sigs | Top Trace |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ])
    clean_rows = [row for row in metrics if not row["warnings"]]
    clean_rows.sort(key=lambda row: (-row["trace_signatures"], -row["question_frames"]))
    for row in clean_rows[:30]:
        summary_lines.append(
            f"| {row['stage']} | {row['ok_samples']} | {row['question_frames']} | "
            f"{row['trace_signatures']} | {row['branch_signatures']} | {row['top_trace_pct']:.0%} |"
        )
    (out_dir / "SUMMARY.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")


def write_bundle_reports(out_dir: Path, bundle_metrics: list[dict[str, Any]]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated": datetime.now(timezone.utc).isoformat(),
        "bundles": bundle_metrics,
    }
    (out_dir / "bundle_metrics.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )

    lines = [
        "# Bundle Trace Diversity Audit",
        "",
        f"Generated: {payload['generated']}",
        f"Bundles audited: {len(bundle_metrics)}",
        "",
        "| Bundle | Sample Stages | Eval Differs | Samples | Trace Sigs | Top Trace | Warnings | Eval Warnings |",
        "| --- | ---: | --- | ---: | ---: | ---: | --- | --- |",
    ]
    for entry in bundle_metrics:
        sample = entry["sample_metrics"]
        eval_metrics = entry.get("eval_metrics")
        eval_warnings = ", ".join(eval_metrics["warnings"]) if eval_metrics else ""
        lines.append(
            f"| {entry['bundle']} | {len(entry['sample_stages'])} | "
            f"{'yes' if eval_metrics else 'no'} | {sample['ok_samples']} | "
            f"{sample['trace_signatures']} | {sample['top_trace_pct']:.0%} | "
            f"{', '.join(sample['warnings'])} | {eval_warnings} |"
        )

    lines.extend(["", "## Bundle Members", ""])
    for entry in bundle_metrics:
        lines.extend([
            f"### {entry['bundle']}",
            "",
            entry["description"],
            "",
            f"Sample stages: {', '.join(entry['sample_stages'])}",
            f"Eval stages: {', '.join(entry['eval_stages'])}",
            "",
        ])
    (out_dir / "BUNDLES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stages", default="6-40", help="Parent stages, e.g. '6-24,29-40'")
    parser.add_argument("--bundle-config", type=Path, default=None, help="RunConfig YAML containing bundle stages")
    parser.add_argument("--samples-per-substage", type=int, default=50)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--base-seed", type=int, default=7303)
    parser.add_argument("--max-substages", type=int, default=None)
    args = parser.parse_args(argv)

    if args.bundle_config is not None:
        config = RunConfig.from_yaml(args.bundle_config)
        all_records, metrics, bundle_metrics = audit_bundle_config(
            config,
            args.samples_per_substage,
            args.base_seed,
        )
        write_reports(args.out, all_records, metrics)
        write_bundle_reports(args.out, bundle_metrics)
        warning_count = sum(1 for row in metrics if row["warnings"])
        print(
            f"audited {len(config.stages)} bundles, {len(metrics)} substages, "
            f"{len(all_records)} samples, {warning_count} substages with warnings -> {args.out}"
        )
        return 0

    parent_stages = parse_parent_stages(args.stages)
    stage_ids = select_stage_ids(parent_stages)
    if args.max_substages is not None:
        stage_ids = stage_ids[: args.max_substages]

    all_records, metrics, _records_by_stage = audit_stage_ids(
        stage_ids,
        args.samples_per_substage,
        args.base_seed,
    )

    write_reports(args.out, all_records, metrics)
    warning_count = sum(1 for row in metrics if row["warnings"])
    print(
        f"audited {len(stage_ids)} substages, {len(all_records)} samples, "
        f"{warning_count} stages with warnings -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
