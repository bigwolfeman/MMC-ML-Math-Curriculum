#!/usr/bin/env python3
"""Read-only generator-repetition audit engine.

This module enumerates the *actual* production generator surface (the composed
curriculum schedule + the live :class:`GeneratorRegistry`), deterministically
samples every declared problem type plus an unforced mixture, and runs the pure
detectors in :mod:`olympiad_data.audit.detectors` over two independent lanes
(raw canonical trace vs. spun+formatted output).

Determinism contract
--------------------
Every sample's RNG seed is a pure function of
``(base_seed, stage, generator, requested_type, sample_index, generation_path)``
via :func:`olympiad_data.vocab.runtime_resolver._sample_seed`, and generation
goes through the same ``_generate_problem`` primitive the vocab audit and
training pipeline use.  Reusing those primitives (rather than re-deriving seeds
here) is deliberate: the audit measures the reproducibility of the *real*
production path, and cannot silently drift from it.  Because each work unit is
independent and seeded only from its own coordinates, results are identical
across repeated runs and across any worker count.

Nothing in this module mutates a generator, the registry, or any config.
"""

from __future__ import annotations

import math
import re
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Optional, Sequence

import yaml

# Canonical production primitives — reused, never re-derived, to avoid drift.
from olympiad_data.vocab.runtime_resolver import (  # noqa: E402
    _generate_problem,
    _sample_seed,
    _stage_digit_bounds,
    _stage_sort_key,
    enumerate_runtime_stage_ids,
)

from olympiad_data.audit.detectors import (
    Finding,
    Sample,
    dominant_template,
    find_adjacent_exact_duplicates,
    find_nonadjacent_exact_duplicates,
    find_normalized_duplicates,
    find_semantic_noops,
    repeated_full_values,
    template_signature,
    unique_ratio,
)

# --------------------------------------------------------------------------- #
# Configuration (plain, picklable — Hydra config is converted into this)
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class ContractRule:
    """A declared problem-type contract, checked against the emitted trace.

    ``type_pattern`` is a regex matched against the problem type.  For matching
    samples, ``forbid_regex`` must NOT appear and ``require_regex`` MUST appear
    in the joined lines of ``lane``.  This is an explicit, extensible allowlist
    — it is *only* applied to types whose name matches ``type_pattern``, never
    inferred for unknown generators.
    """

    type_pattern: str
    lane: str = "raw"
    forbid_regex: Optional[str] = None
    require_regex: Optional[str] = None
    description: str = ""


@dataclass(frozen=True)
class AuditConfig:
    seed: int = 20260716
    difficulty: float = 1.0
    samples_per_problem_type: int = 24
    mixture_samples_per_generator: int = 48
    certify: bool = True
    use_z3: bool = True
    certify_policy: str = "olympiad_certified"
    certify_samples_per_surface: int = 6
    min_unique_question_ratio: float = 0.5
    min_unique_trace_ratio: float = 0.7
    max_dominant_template_frac: float = 0.6
    report_normalized: bool = True
    report_noops: bool = True
    contract_rules: tuple[ContractRule, ...] = ()
    min_steps_default: int = 1
    max_steps_default: int = 40
    lanes: tuple[str, ...] = ("raw", "formatted")


@dataclass(frozen=True)
class WorkUnit:
    """One independently-auditable ``(generator, requested_type|mixture)`` group."""

    stage: str
    generator: str
    requested_type: Optional[str]
    generation_path: str  # "problem_type" | "mixture"
    n_samples: int
    declared_types: tuple[str, ...]
    min_steps: int
    max_steps: int
    max_digits: Optional[int]
    min_digits: Optional[int]


@dataclass
class WorkUnitResult:
    findings: list[Finding]
    stats: dict


# --------------------------------------------------------------------------- #
# Per-process singletons (spinner/formatter are stateless for our use)
# --------------------------------------------------------------------------- #

_SPINNER = None
_FORMATTER = None


def _spinner():
    global _SPINNER
    if _SPINNER is None:
        from olympiad_data.language import create_spinner

        # spin_problem_deterministic() ignores the spinner's own seed (it uses a
        # local Random(seed) per call), so any construction seed is fine.
        _SPINNER = create_spinner(seed=0)
    return _SPINNER


def _formatter():
    global _FORMATTER
    if _FORMATTER is None:
        from olympiad_data.core.formatter import ProblemFormatter

        _FORMATTER = ProblemFormatter()
    return _FORMATTER


# --------------------------------------------------------------------------- #
# Deterministic sampling
# --------------------------------------------------------------------------- #


def _seed_numpy(seed: int) -> None:
    try:
        import numpy as np

        np.random.seed(seed & 0xFFFFFFFF)
    except Exception:
        pass


def generate_sample(
    generator: Any,
    unit: WorkUnit,
    cfg: AuditConfig,
    sample_index: int,
) -> Sample:
    """Deterministically generate one sample and project it into both lanes."""

    requested = unit.requested_type
    gen_seed = _sample_seed(
        cfg.seed, unit.stage, unit.generator, requested, sample_index, unit.generation_path
    )
    spin_seed = _sample_seed(
        cfg.seed, unit.stage, unit.generator, requested, sample_index, unit.generation_path + "|spin"
    )

    coords = dict(
        stage=unit.stage,
        generator=unit.generator,
        requested_type=requested,
        generation_path=unit.generation_path,
        sample_index=sample_index,
        gen_seed=gen_seed,
        spin_seed=spin_seed,
    )

    _seed_numpy(gen_seed)
    try:
        problem = _generate_problem(
            generator=generator,
            problem_type=requested,
            difficulty=cfg.difficulty,
            max_digits=unit.max_digits,
            min_digits=unit.min_digits,
            seed=gen_seed,
        )
    except Exception as exc:  # generation failed — no lane data
        return Sample(
            produced_type=None,
            error=str(exc),
            error_type=type(exc).__name__,
            **coords,
        )

    raw_lines = tuple(str(step.content) for step in problem.steps)
    raw_ops = tuple(step.operation for step in problem.steps)

    fmt_question = fmt_answer = fmt_full = ""
    fmt_lines: tuple[str, ...] = ()
    format_error: Optional[str] = None
    try:
        spun = _spinner().spin_problem_deterministic(problem, seed=spin_seed)
        formatted = _formatter().format(spun)
        fmt_full = formatted.scratch_text
        parsed = _formatter().parse_formatted_text(formatted.text)
        fmt_question = str(parsed.get("question", "")).strip()
        fmt_answer = str(parsed.get("answer", "")).strip()
        fmt_lines = tuple(str(line) for line in parsed.get("steps", []))
    except Exception as exc:
        format_error = f"{type(exc).__name__}: {exc}"

    return Sample(
        produced_type=str(problem.problem_type),
        raw_question=str(problem.question_template),
        raw_answer=str(problem.answer),
        raw_lines=raw_lines,
        raw_ops=raw_ops,
        fmt_question=fmt_question,
        fmt_answer=fmt_answer,
        fmt_lines=fmt_lines,
        fmt_full_trace=fmt_full,
        step_count=len(problem.steps),
        format_error=format_error,
        **coords,
    )


# --------------------------------------------------------------------------- #
# Per-surface detector orchestration
# --------------------------------------------------------------------------- #

# Severity by lane for the intra-trace duplicate detectors.  Raw-lane symbolic
# duplication is the motivating bug class → CRITICAL; the formatted lane carries
# the same canonical trace, so it is rated one notch lower to avoid double
# critical-flagging the same underlying defect.
_ADJACENT_SEVERITY = {"raw": "CRITICAL", "formatted": "HIGH"}
_NONADJACENT_SEVERITY = {"raw": "HIGH", "formatted": "MEDIUM"}
_NORMALIZED_SEVERITY = {"raw": "MEDIUM", "formatted": "LOW"}


def _rep_text(sample: Sample, lane: str, idxs: Sequence[int]) -> str:
    lines = sample.lines(lane)
    return " ⏎ ".join(lines[i] for i in idxs if 0 <= i < len(lines))


def run_work_unit(unit: WorkUnit, cfg: AuditConfig, generator: Any) -> WorkUnitResult:
    """Generate the unit's samples and run every detector, returning findings."""

    findings: list[Finding] = []
    samples = [generate_sample(generator, unit, cfg, i) for i in range(unit.n_samples)]
    ok = [s for s in samples if s.error is None]

    base = dict(
        stage=unit.stage,
        generator=unit.generator,
        requested_type=unit.requested_type,
        generation_path=unit.generation_path,
    )

    # -- determinism self-check: regenerate sample 0 and require identity ---- #
    if samples:
        again = generate_sample(generator, unit, cfg, 0)
        first = samples[0]
        same = (
            again.error == first.error
            and again.raw_question == first.raw_question
            and again.raw_answer == first.raw_answer
            and again.raw_lines == first.raw_lines
        )
        if not same:
            findings.append(
                Finding(
                    detector="non_deterministic_generation",
                    severity="HIGH",
                    lane="raw",
                    message=(
                        "Regenerating sample 0 with the identical seed produced "
                        "different output — generator ignores the seeded RNG."
                    ),
                    seeds=(first.gen_seed,),
                    sample_text=_rep_text(first, "raw", range(min(3, len(first.raw_lines)))),
                    **base,
                )
            )

    # -- generation / format failures --------------------------------------- #
    gen_errors = [s for s in samples if s.error is not None]
    if gen_errors:
        e0 = gen_errors[0]
        findings.append(
            Finding(
                detector="generation_error",
                severity="CRITICAL",
                lane="raw",
                message=f"{len(gen_errors)}/{len(samples)} samples raised during generation: "
                f"{e0.error_type}: {e0.error}",
                repetition_rate=len(gen_errors) / len(samples),
                sample_indices=tuple(s.sample_index for s in gen_errors),
                seeds=tuple(s.gen_seed for s in gen_errors[:8]),
                sample_text=f"{e0.error_type}: {e0.error}",
                **base,
            )
        )
    fmt_errors = [s for s in ok if s.format_error is not None]
    if fmt_errors:
        e0 = fmt_errors[0]
        findings.append(
            Finding(
                detector="format_error",
                severity="HIGH",
                lane="formatted",
                message=f"{len(fmt_errors)}/{len(ok)} samples raised during spin/format: {e0.format_error}",
                repetition_rate=len(fmt_errors) / max(1, len(ok)),
                sample_indices=tuple(s.sample_index for s in fmt_errors),
                seeds=tuple(s.spin_seed for s in fmt_errors[:8]),
                sample_text=str(e0.format_error),
                **base,
            )
        )

    # -- intra-trace detectors (aggregated across samples, per lane) --------- #
    for lane in cfg.lanes:
        lane_ok = [s for s in ok if (lane == "raw" or s.format_error is None)]
        _intra_trace_findings(findings, lane, lane_ok, cfg, base)

    # -- step-count violations against the stage config --------------------- #
    _step_count_findings(findings, ok, unit, base)

    # -- cross-sample repetition (per lane) --------------------------------- #
    stats: dict = dict(
        **base,
        n_samples=len(samples),
        n_errors=len(gen_errors),
        n_format_errors=len(fmt_errors),
    )
    for lane in cfg.lanes:
        lane_ok = [s for s in ok if (lane == "raw" or s.format_error is None)]
        stats[lane] = _cross_sample_findings(findings, lane, lane_ok, cfg, base)

    # -- semantic no-ops (raw lane only; canonical trace) ------------------- #
    if cfg.report_noops:
        _noop_findings(findings, ok, base)

    # -- problem-type routing / coverage ------------------------------------ #
    stats["produced_type_distribution"] = _type_routing_findings(findings, ok, unit, base)

    # -- declared contract rules -------------------------------------------- #
    _contract_findings(findings, ok, unit, cfg, base)

    # -- certification ------------------------------------------------------ #
    stats["cert"] = _certification_findings(findings, ok, unit, cfg, base)

    return WorkUnitResult(findings=findings, stats=stats)


def _intra_trace_findings(
    findings: list[Finding],
    lane: str,
    samples: list[Sample],
    cfg: AuditConfig,
    base: dict,
) -> None:
    adjacent: list[Sample] = []
    adjacent_pairs: dict[int, list[tuple[int, int]]] = {}
    nonadjacent: list[Sample] = []
    nonadjacent_pairs: dict[int, list[tuple[int, int]]] = {}
    normalized: list[Sample] = []
    normalized_pairs: dict[int, list[tuple[int, int, str]]] = {}

    for s in samples:
        lines = s.lines(lane)
        adj = find_adjacent_exact_duplicates(lines)
        if adj:
            adjacent.append(s)
            adjacent_pairs[s.sample_index] = adj
        nonadj = find_nonadjacent_exact_duplicates(lines)
        if nonadj:
            nonadjacent.append(s)
            nonadjacent_pairs[s.sample_index] = nonadj
        if cfg.report_normalized:
            norm = find_normalized_duplicates(lines)
            if norm:
                normalized.append(s)
                normalized_pairs[s.sample_index] = norm

    if adjacent:
        s0 = adjacent[0]
        pair = adjacent_pairs[s0.sample_index][0]
        findings.append(
            Finding(
                detector="adjacent_exact_duplicate_line",
                severity=_ADJACENT_SEVERITY[lane],
                lane=lane,
                message=f"{len(adjacent)}/{len(samples)} samples contain adjacent byte-identical trace lines.",
                repetition_rate=len(adjacent) / max(1, len(samples)),
                sample_indices=tuple(s.sample_index for s in adjacent),
                line_indices=pair,
                seeds=tuple(s.gen_seed for s in adjacent[:8]),
                sample_text=_rep_text(s0, lane, pair),
                **base,
            )
        )
    if nonadjacent:
        s0 = nonadjacent[0]
        pair = nonadjacent_pairs[s0.sample_index][0]
        findings.append(
            Finding(
                detector="nonadjacent_exact_duplicate_line",
                severity=_NONADJACENT_SEVERITY[lane],
                lane=lane,
                message=f"{len(nonadjacent)}/{len(samples)} samples contain non-adjacent byte-identical trace lines.",
                repetition_rate=len(nonadjacent) / max(1, len(samples)),
                sample_indices=tuple(s.sample_index for s in nonadjacent),
                line_indices=pair,
                seeds=tuple(s.gen_seed for s in nonadjacent[:8]),
                sample_text=_rep_text(s0, lane, pair),
                **base,
            )
        )
    if normalized:
        s0 = normalized[0]
        triple = normalized_pairs[s0.sample_index][0]
        findings.append(
            Finding(
                detector="normalized_duplicate_line",
                severity=_NORMALIZED_SEVERITY[lane],
                lane=lane,
                message=f"{len(normalized)}/{len(samples)} samples contain lines equal only after "
                f"stripping whitespace/math wrappers.",
                repetition_rate=len(normalized) / max(1, len(samples)),
                sample_indices=tuple(s.sample_index for s in normalized),
                line_indices=(triple[0], triple[1]),
                seeds=tuple(s.gen_seed for s in normalized[:8]),
                sample_text=_rep_text(s0, lane, (triple[0], triple[1])),
                kind=triple[2],
                **base,
            )
        )


def _step_count_findings(
    findings: list[Finding], samples: list[Sample], unit: WorkUnit, base: dict
) -> None:
    violations = [
        s for s in samples if s.step_count < unit.min_steps or s.step_count > unit.max_steps
    ]
    if violations:
        counts = sorted({s.step_count for s in violations})
        findings.append(
            Finding(
                detector="step_count_violation",
                severity="MEDIUM",
                lane="raw",
                message=f"{len(violations)}/{len(samples)} samples violate stage step bounds "
                f"[{unit.min_steps}, {unit.max_steps}]; observed step counts {counts}.",
                repetition_rate=len(violations) / max(1, len(samples)),
                sample_indices=tuple(s.sample_index for s in violations),
                seeds=tuple(s.gen_seed for s in violations[:8]),
                sample_text=f"observed step counts {counts} vs allowed [{unit.min_steps}, {unit.max_steps}]",
                extra={"min_steps": unit.min_steps, "max_steps": unit.max_steps},
                **base,
            )
        )


def _cross_sample_findings(
    findings: list[Finding],
    lane: str,
    samples: list[Sample],
    cfg: AuditConfig,
    base: dict,
) -> dict:
    stat: dict = {}
    if not samples:
        return stat

    questions = [s.question(lane) for s in samples]
    traces = [s.lines(lane) if lane == "raw" else s.fmt_full_trace for s in samples]
    pairs = [(questions[i], traces[i]) for i in range(len(samples))]
    sigs = [template_signature(s.lines(lane)) for s in samples]

    q_ratio = unique_ratio(questions)
    t_ratio = unique_ratio(traces)
    top_sig, top_count, top_frac = dominant_template(sigs)
    stat["unique_question_ratio"] = q_ratio
    stat["unique_trace_ratio"] = t_ratio
    stat["dominant_template_frac"] = top_frac

    def _sample_for(indices: list[int]) -> Sample:
        return samples[indices[0]]

    # repeated full questions
    for value, idxs in repeated_full_values(questions):
        if len(idxs) > 1:
            s0 = _sample_for(idxs)
            findings.append(
                Finding(
                    detector="repeated_full_question",
                    severity="MEDIUM",
                    lane=lane,
                    message=f"Question repeats across {len(idxs)}/{len(samples)} samples.",
                    repetition_rate=len(idxs) / len(samples),
                    sample_indices=tuple(samples[i].sample_index for i in idxs),
                    seeds=tuple(samples[i].gen_seed for i in idxs[:8]),
                    sample_text=str(value)[:400],
                    **base,
                )
            )
            break  # one representative finding per lane

    # repeated full traces
    for value, idxs in repeated_full_values(traces):
        if len(idxs) > 1:
            s0 = _sample_for(idxs)
            findings.append(
                Finding(
                    detector="repeated_full_trace",
                    severity="HIGH",
                    lane=lane,
                    message=f"Full reasoning trace repeats across {len(idxs)}/{len(samples)} samples.",
                    repetition_rate=len(idxs) / len(samples),
                    sample_indices=tuple(samples[i].sample_index for i in idxs),
                    seeds=tuple(samples[i].gen_seed for i in idxs[:8]),
                    sample_text=_rep_text(s0, lane, range(min(4, len(s0.lines(lane))))),
                    **base,
                )
            )
            break

    # repeated question/trace pairs
    for value, idxs in repeated_full_values(pairs):
        if len(idxs) > 1:
            s0 = _sample_for(idxs)
            findings.append(
                Finding(
                    detector="repeated_question_trace_pair",
                    severity="MEDIUM",
                    lane=lane,
                    message=f"Identical (question, trace) pair across {len(idxs)}/{len(samples)} samples.",
                    repetition_rate=len(idxs) / len(samples),
                    sample_indices=tuple(samples[i].sample_index for i in idxs),
                    seeds=tuple(samples[i].gen_seed for i in idxs[:8]),
                    sample_text=str(value[0])[:200],
                    **base,
                )
            )
            break

    if q_ratio < cfg.min_unique_question_ratio:
        findings.append(
            Finding(
                detector="low_unique_question_ratio",
                severity="MEDIUM",
                lane=lane,
                message=f"Unique-question ratio {q_ratio:.3f} < {cfg.min_unique_question_ratio}.",
                repetition_rate=1.0 - q_ratio,
                sample_text=f"{len(set(questions))} unique of {len(questions)}",
                **base,
            )
        )
    if t_ratio < cfg.min_unique_trace_ratio:
        findings.append(
            Finding(
                detector="low_unique_trace_ratio",
                severity="HIGH" if lane == "raw" else "MEDIUM",
                lane=lane,
                message=f"Unique-trace ratio {t_ratio:.3f} < {cfg.min_unique_trace_ratio}.",
                repetition_rate=1.0 - t_ratio,
                sample_text=f"{len(set(traces))} unique of {len(traces)}",
                **base,
            )
        )
    if top_frac > cfg.max_dominant_template_frac and top_count > 1:
        findings.append(
            Finding(
                detector="dominant_template",
                severity="MEDIUM",
                lane=lane,
                message=f"Dominant digit-masked template covers {top_frac:.3f} "
                f"({top_count}/{len(samples)}) > {cfg.max_dominant_template_frac}.",
                repetition_rate=top_frac,
                sample_text=(top_sig or "")[:400],
                **base,
            )
        )
    return stat


def _noop_findings(findings: list[Finding], samples: list[Sample], base: dict) -> None:
    by_kind: dict[str, list[Sample]] = {}
    example: dict[str, tuple[Sample, int]] = {}
    for s in samples:
        for idx, kind in find_semantic_noops(s.raw_lines):
            by_kind.setdefault(kind, []).append(s)
            example.setdefault(kind, (s, idx))
    for kind, hits in by_kind.items():
        n_samples_hit = len({s.sample_index for s in hits})
        s0, line_idx = example[kind]
        findings.append(
            Finding(
                detector="semantic_noop",
                severity="INFO",
                lane="raw",
                message=f"Consecutive/identity no-op ({kind}) present in "
                f"{n_samples_hit}/{len(samples)} samples (reported, not a bug).",
                repetition_rate=n_samples_hit / max(1, len(samples)),
                sample_indices=tuple(sorted({s.sample_index for s in hits}))[:32],
                line_indices=(line_idx,),
                seeds=(s0.gen_seed,),
                sample_text=s0.raw_lines[line_idx] if line_idx < len(s0.raw_lines) else "",
                kind=kind,
                **base,
            )
        )


def _type_routing_findings(
    findings: list[Finding], samples: list[Sample], unit: WorkUnit, base: dict
) -> dict:
    distribution: dict[str, int] = {}
    for s in samples:
        if s.produced_type is not None:
            distribution[s.produced_type] = distribution.get(s.produced_type, 0) + 1

    if unit.generation_path == "problem_type" and unit.requested_type is not None:
        mismatched = [
            s for s in samples if s.produced_type is not None and s.produced_type != unit.requested_type
        ]
        if mismatched:
            m0 = mismatched[0]
            findings.append(
                Finding(
                    detector="requested_type_ignored",
                    severity="HIGH",
                    lane="raw",
                    message=f"Requested problem_type '{unit.requested_type}' but "
                    f"{len(mismatched)}/{len(samples)} samples produced a different type "
                    f"(e.g. '{m0.produced_type}').",
                    repetition_rate=len(mismatched) / max(1, len(samples)),
                    produced_type=m0.produced_type,
                    sample_indices=tuple(s.sample_index for s in mismatched),
                    seeds=tuple(s.gen_seed for s in mismatched[:8]),
                    sample_text=f"requested={unit.requested_type} produced={m0.produced_type}",
                    **base,
                )
            )
    elif unit.generation_path == "mixture" and unit.declared_types:
        never = [t for t in unit.declared_types if distribution.get(t, 0) == 0]
        if never:
            findings.append(
                Finding(
                    detector="declared_type_never_produced",
                    severity="MEDIUM",
                    lane="raw",
                    message=f"{len(never)}/{len(unit.declared_types)} declared problem types never "
                    f"appear in {len(samples)} unforced samples: {never[:8]}.",
                    repetition_rate=len(never) / max(1, len(unit.declared_types)),
                    sample_text=", ".join(never[:12]),
                    extra={"never_produced": never, "distribution": distribution},
                    **base,
                )
            )
    return distribution


def _contract_findings(
    findings: list[Finding],
    samples: list[Sample],
    unit: WorkUnit,
    cfg: AuditConfig,
    base: dict,
) -> None:
    for rule in cfg.contract_rules:
        pattern = re.compile(rule.type_pattern)
        forbid = re.compile(rule.forbid_regex) if rule.forbid_regex else None
        require = re.compile(rule.require_regex) if rule.require_regex else None
        violators: list[tuple[Sample, str]] = []
        for s in samples:
            ptype = s.produced_type or unit.requested_type or ""
            if not pattern.search(ptype):
                continue
            joined = "\n".join(s.lines(rule.lane))
            if forbid is not None and forbid.search(joined):
                violators.append((s, "forbidden pattern present"))
            elif require is not None and not require.search(joined):
                violators.append((s, "required pattern absent"))
        if violators:
            s0, why = violators[0]
            findings.append(
                Finding(
                    detector="contract_violation",
                    severity="HIGH",
                    lane=rule.lane,
                    message=f"Contract '{rule.description or rule.type_pattern}' violated in "
                    f"{len(violators)}/{len(samples)} samples ({why}).",
                    repetition_rate=len(violators) / max(1, len(samples)),
                    produced_type=s0.produced_type,
                    sample_indices=tuple(s.sample_index for s, _ in violators),
                    seeds=tuple(s.gen_seed for s, _ in violators[:8]),
                    sample_text=_rep_text(s0, rule.lane, range(min(4, len(s0.lines(rule.lane))))),
                    extra={"rule": rule.type_pattern, "reason": why},
                    **base,
                )
            )


def _certification_findings(
    findings: list[Finding],
    samples: list[Sample],
    unit: WorkUnit,
    cfg: AuditConfig,
    base: dict,
) -> dict:
    stat = {"attempted": 0, "accepted": 0, "rejected": 0, "levels": {}}
    if not cfg.certify or not samples:
        return stat
    from olympiad_data.certification import build_certification_report

    # deterministic subsample (evenly spaced) so the certification lane is
    # reproducible and independent of sample ordering.
    k = min(cfg.certify_samples_per_surface, len(samples))
    if k <= 0:
        return stat
    step = max(1, len(samples) // k)
    chosen = samples[::step][:k]

    rejected: list[tuple[Sample, str, str, str]] = []
    for s in chosen:
        # rebuild the exact Problem the sample came from (cheap, deterministic).
        try:
            report = _certify_sample(s, unit, cfg)
        except Exception as exc:  # certifier itself failed
            rejected.append((s, "n/a", "n/a", f"certifier raised: {type(exc).__name__}: {exc}"))
            stat["attempted"] += 1
            stat["rejected"] += 1
            continue
        stat["attempted"] += 1
        lvl = report.achieved_level.value
        stat["levels"][lvl] = stat["levels"].get(lvl, 0) + 1
        if report.accepted:
            stat["accepted"] += 1
        else:
            stat["rejected"] += 1
            failed = [
                f"{c.backend}:{c.kind}:{c.status.value}"
                for c in report.checks
                if c.status.value != "verified"
            ]
            rejected.append(
                (s, report.achieved_level.value, report.required_level.value, "; ".join(failed[:6]))
            )
    if rejected:
        s0, achieved, required, detail = rejected[0]
        findings.append(
            Finding(
                detector="certification_failure",
                severity="HIGH",
                lane="raw",
                message=f"{len(rejected)}/{stat['attempted']} certified samples were REJECTED "
                f"(achieved {achieved}, required {required}).",
                repetition_rate=len(rejected) / max(1, stat["attempted"]),
                produced_type=s0.produced_type,
                sample_indices=tuple(s.sample_index for s, *_ in rejected),
                seeds=tuple(s.gen_seed for s, *_ in rejected[:8]),
                sample_text=detail,
                extra={"achieved": achieved, "required": required},
                **base,
            )
        )
    return stat


def _certify_sample(sample: Sample, unit: WorkUnit, cfg: AuditConfig):
    """Regenerate the sample's Problem (same seed) and certify it, non-raising."""

    from olympiad_data.certification import build_certification_report
    from olympiad_data.generators.registry import GeneratorRegistry

    generator = GeneratorRegistry.get(unit.generator)
    _seed_numpy(sample.gen_seed)
    problem = _generate_problem(
        generator=generator,
        problem_type=unit.requested_type,
        difficulty=cfg.difficulty,
        max_digits=unit.max_digits,
        min_digits=unit.min_digits,
        seed=sample.gen_seed,
    )
    return build_certification_report(
        problem, policy=cfg.certify_policy, use_z3=cfg.use_z3
    )


# --------------------------------------------------------------------------- #
# Production surface enumeration + exclusions
# --------------------------------------------------------------------------- #


@dataclass
class ExclusionReport:
    curriculum_config: str
    production_stage_count: int
    bundle_stages: list[str]
    reserved_skeleton_stages: dict[str, str]
    retired_parent_stages: dict[str, str]
    deprecated_stages: list[str]
    registered_not_in_production: list[str]

    def to_dict(self) -> dict:
        return {
            "curriculum_config": self.curriculum_config,
            "production_stage_count": self.production_stage_count,
            "bundle_stages": self.bundle_stages,
            "reserved_skeleton_stages": self.reserved_skeleton_stages,
            "retired_parent_stages": self.retired_parent_stages,
            "deprecated_stages": self.deprecated_stages,
            "registered_not_in_production": self.registered_not_in_production,
        }


def compose_production_surface(
    curriculum_config: str | Path,
    config_root: str | Path,
) -> tuple[list[str], ExclusionReport]:
    """Return the ordered production sample stages and an exclusion report.

    Stages come from the composed schedule (``compose_schedule_fragments``),
    which is the authoritative production curriculum and itself raises if any
    sample stage lacks a registered generator.  The exclusion report names every
    stage that is registered but *not* sampled in production, split by reason.
    """

    import olympiad_data.generators  # noqa: F401  (registration side effects)
    from olympiad_data.curriculum.schedule_compose import (
        compose_schedule_fragments,
        real_sample_stages,
    )
    from olympiad_data.curriculum.stages import _get_deprecated_stages

    config_root = Path(config_root)
    curriculum_config = Path(curriculum_config)
    document = yaml.safe_load(curriculum_config.read_text(encoding="utf-8")) or {}
    fragments = document.get("schedule_fragments")
    if not isinstance(fragments, list):
        raise ValueError(f"{curriculum_config} has no schedule_fragments list")
    stage1_id = str(document.get("stage1", {}).get("stage_id", "bundle.stage1"))

    schedule = compose_schedule_fragments(
        fragments, config_root=config_root, stage1_id=stage1_id
    )
    production = list(real_sample_stages(schedule))

    bundle_stages = sorted(
        {str(s["stage_id"]) for s in schedule if str(s["stage_id"]).startswith("bundle.")}
    )
    reserved = {
        str(k): str(v)
        for k, v in (document.get("reserved_parent_stages", {}) or {}).items()
    }
    # Retired bands differ from reserved ones: their generators exist, they are
    # just deliberately never scheduled (band 57 folded into 24-27). Reporting
    # them separately keeps "generator exists but is not trained" auditable
    # instead of looking like an accidental schedule gap.
    retired = {
        str(k): str(v)
        for k, v in (document.get("retired_parent_stages", {}) or {}).items()
    }
    deprecated = sorted(
        (str(s) for s in _get_deprecated_stages()), key=_stage_sort_key
    )

    prod_set = set(production)
    all_registered = {str(s) for s in enumerate_runtime_stage_ids()}
    # meaningful "generator exists but not scheduled": substage-form ids only,
    # excluding deprecated (already reported) and bare integer aggregate keys.
    registered_not_in_production = sorted(
        (
            s
            for s in all_registered
            if "." in s and s not in prod_set and s not in set(deprecated)
        ),
        key=_stage_sort_key,
    )

    report = ExclusionReport(
        curriculum_config=str(curriculum_config),
        production_stage_count=len(production),
        bundle_stages=bundle_stages,
        reserved_skeleton_stages=reserved,
        retired_parent_stages=retired,
        deprecated_stages=deprecated,
        registered_not_in_production=registered_not_in_production,
    )
    return production, report


def build_work_units(
    stages: Sequence[str],
    cfg: AuditConfig,
    get_generator: Optional[Callable[[str], Any]] = None,
    generator_names_for_stage: Optional[Callable[[str], Sequence[str]]] = None,
) -> list[WorkUnit]:
    """Expand stages into per-(generator, problem_type|mixture) work units.

    ``get_generator`` / ``generator_names_for_stage`` default to the live
    registry; tests override them to inject fixture generators without touching
    global registry state.
    """

    from olympiad_data.curriculum.stages import get_stage_config
    from olympiad_data.generators.registry import GeneratorRegistry

    if get_generator is None:
        get_generator = GeneratorRegistry.get
    if generator_names_for_stage is None:
        generator_names_for_stage = lambda s: GeneratorRegistry.for_stage(s, instantiate=False)

    units: list[WorkUnit] = []
    for stage in stages:
        names = list(generator_names_for_stage(stage))
        try:
            sconf = get_stage_config(stage)
            min_steps = int(getattr(sconf, "min_steps", cfg.min_steps_default))
            max_steps = int(getattr(sconf, "max_steps", cfg.max_steps_default))
        except Exception:
            min_steps, max_steps = cfg.min_steps_default, cfg.max_steps_default
        max_digits, min_digits = _stage_digit_bounds(get_stage_config, stage)

        for name in names:
            gen = get_generator(name)
            types = tuple(dict.fromkeys(getattr(gen, "problem_types", ()) or ()))
            for ptype in types:
                units.append(
                    WorkUnit(
                        stage=str(stage),
                        generator=name,
                        requested_type=str(ptype),
                        generation_path="problem_type",
                        n_samples=cfg.samples_per_problem_type,
                        declared_types=types,
                        min_steps=min_steps,
                        max_steps=max_steps,
                        max_digits=max_digits,
                        min_digits=min_digits,
                    )
                )
            units.append(
                WorkUnit(
                    stage=str(stage),
                    generator=name,
                    requested_type=None,
                    generation_path="mixture",
                    n_samples=cfg.mixture_samples_per_generator,
                    declared_types=types,
                    min_steps=min_steps,
                    max_steps=max_steps,
                    max_digits=max_digits,
                    min_digits=min_digits,
                )
            )
    return units


# --------------------------------------------------------------------------- #
# Runner (serial + deterministic parallel)
# --------------------------------------------------------------------------- #


def _worker_entry(unit: WorkUnit, cfg: AuditConfig) -> WorkUnitResult:
    import olympiad_data.generators  # noqa: F401
    from olympiad_data.generators.registry import GeneratorRegistry

    generator = GeneratorRegistry.get(unit.generator)
    return run_work_unit(unit, cfg, generator)


def _finding_sort_key(f: Finding) -> tuple:
    return (
        _stage_sort_key(f.stage),
        f.generator,
        f.generation_path,
        f.requested_type or "",
        f.detector,
        f.lane,
    )


def run_audit(
    units: Sequence[WorkUnit],
    cfg: AuditConfig,
    *,
    num_workers: int = 1,
    get_generator: Optional[Callable[[str], Any]] = None,
    progress: Optional[Callable[[int, int], None]] = None,
) -> tuple[list[Finding], list[dict]]:
    """Run every work unit and return (sorted findings, per-unit stats).

    Results are identical for any ``num_workers`` because each unit is seeded
    only from its own coordinates.  ``get_generator`` (fixture injection) forces
    the serial path since fixtures are not resolvable by the registry workers.
    """

    findings: list[Finding] = []
    stats: list[dict] = []
    total = len(units)

    if num_workers <= 1 or get_generator is not None:
        from olympiad_data.generators.registry import GeneratorRegistry

        resolve = get_generator or GeneratorRegistry.get
        for i, unit in enumerate(units):
            result = run_work_unit(unit, cfg, resolve(unit.generator))
            findings.extend(result.findings)
            stats.append(result.stats)
            if progress:
                progress(i + 1, total)
    else:
        with ProcessPoolExecutor(max_workers=num_workers) as pool:
            futures = {pool.submit(_worker_entry, unit, cfg): unit for unit in units}
            done = 0
            for future in as_completed(futures):
                result = future.result()
                findings.extend(result.findings)
                stats.append(result.stats)
                done += 1
                if progress:
                    progress(done, total)

    findings.sort(key=_finding_sort_key)
    return findings, stats
