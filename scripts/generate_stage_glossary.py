#!/usr/bin/env python3
"""Generate stage glossary manifest and per-substage sample docs.

Writes:
  documentation/references/stages/README.md    — top-level glossary index
  documentation/references/stages/manifest.md  — full substage manifest (markdown)
  documentation/references/stages/<category>/stage-NN/<id>.md

Categories follow the composed training schedule (11 folders, not 88).

Uses the training pipeline: generate → WordSpinner → ProblemFormatter.

Usage:
  PYTHONPATH=src python scripts/generate_stage_glossary.py --all --clean
  PYTHONPATH=src python scripts/generate_stage_glossary.py --category core-skills
  PYTHONPATH=src python scripts/generate_stage_glossary.py --parent 2 --samples 10
"""
from __future__ import annotations

import argparse
import random
import re
import shutil
import sys
import traceback
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS_ROOT = PROJECT_ROOT / "documentation" / "references" / "stages"
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import olympiad_data.generators  # noqa: F401
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.curriculum.stages import (
    STAGE_CONFIGS,
    SUBSTAGE_CONFIGS,
    _get_deprecated_stages,
    _stage_sort_key,
    get_substages,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS
from olympiad_data.language.spinner import WordSpinner


@dataclass(frozen=True, slots=True)
class StageCategory:
    order: int
    id: str
    title: str
    description: str
    parents: tuple[int, ...]

    @property
    def folder(self) -> str:
        return f"{self.order:02d}-{self.id}"


# Aligned with configs/curriculum/stage1_joint_then_full_warmup_all.yaml fragments.
STAGE_CATEGORIES: tuple[StageCategory, ...] = (
    StageCategory(
        1,
        "special-case",
        "Special Case",
        "Baseline addition and format-only structure learning (stages 0–1).",
        (0, 1),
    ),
    StageCategory(
        2,
        "core-skills",
        "Core Skills",
        "Arithmetic, fractions, decimals, algebra, and early strategy bridges (stages 2–8).",
        tuple(range(2, 9)),
    ),
    StageCategory(
        3,
        "geometry",
        "Geometry",
        "Euclidean foundations through coordinate synthesis (stages 9–11).",
        (9, 10, 11),
    ),
    StageCategory(
        4,
        "competition-strategy",
        "Competition Strategy",
        "Algebraic, inequality, functional-equation, combinatorics, and NT strategy (12–16).",
        tuple(range(12, 17)),
    ),
    StageCategory(
        5,
        "proof-machinery",
        "Proof Machinery",
        "Strategy recognition, formal atoms, and ATOMS/REFUTE/DESCENT proof bands (17–28).",
        tuple(range(17, 29)),
    ),
    StageCategory(
        6,
        "post-imo",
        "Post-IMO",
        "Advanced assembly and IMO-style multi-lemma stages (29–40).",
        tuple(range(29, 41)),
    ),
    StageCategory(
        7,
        "rounded-closure",
        "Rounded Closure",
        "Formal bridge, boolean logic, and rounded-closure bands; stage 57 is retired (41–57).",
        tuple(range(41, 58)),
    ),
    StageCategory(
        8,
        "verified-goal",
        "Verified Goal",
        "Certified goal-checking and leaf verification (58–62).",
        tuple(range(58, 63)),
    ),
    StageCategory(
        9,
        "expansion",
        "Expansion",
        "Olympiad expansion and advanced tactic bands (63–70).",
        tuple(range(63, 71)),
    ),
    StageCategory(
        10,
        "breadth",
        "Breadth",
        "Cross-domain breadth and capstone assembly (71–84).",
        tuple(range(71, 85)),
    ),
    StageCategory(
        11,
        "ir-bridge",
        "IR Bridge",
        "NL extraction and IR compute replay (85; deprecated as a training path).",
        (85,),
    ),
)

_PARENT_TO_CATEGORY: dict[int, str] = {
    parent: cat.id for cat in STAGE_CATEGORIES for parent in cat.parents
}


@dataclass
class StageRecord:
    stage_id: str
    parent: int
    category: str
    name: str
    description: str
    deprecated: bool
    generators: list[str] = field(default_factory=list)
    has_generators: bool = False
    domains: list[str] = field(default_factory=list)
    mastery: float | None = None
    min_steps: int | None = None
    max_steps: int | None = None
    allowed_operations: list[str] | None = None
    sample_errors: list[str] = field(default_factory=list)
    doc_path: str | None = None


def category_for_parent(parent: int) -> str:
    if parent not in _PARENT_TO_CATEGORY:
        raise ValueError(
            f"parent stage {parent} is not mapped to a documentation category; "
            f"extend STAGE_CATEGORIES in generate_stage_glossary.py"
        )
    return _PARENT_TO_CATEGORY[parent]


def category_by_id(cat_id: str) -> StageCategory:
    slug = cat_id
    if len(cat_id) >= 4 and cat_id[2] == "-" and cat_id[:2].isdigit():
        slug = cat_id[3:]
    for cat in STAGE_CATEGORIES:
        if cat.id == slug or cat.folder == cat_id:
            return cat
    valid = ", ".join(f"{c.folder} ({c.id})" for c in STAGE_CATEGORIES)
    raise ValueError(f"unknown category {cat_id!r}; expected one of: {valid}")


def category_folder_for_slug(slug: str) -> str:
    return category_by_id(slug).folder


def stage_parent_dir(parent: int) -> str:
    return f"stage-{parent}"


def substage_doc_rel(stage_id: str, parent: int) -> str:
    safe = stage_id.replace("/", "-")
    folder = category_folder_for_slug(category_for_parent(parent))
    return f"{folder}/{stage_parent_dir(parent)}/{safe}.md"


def collect_integer_stage(stage_num: int) -> StageRecord:
    cfg = STAGE_CONFIGS.get(stage_num)
    if cfg is None:
        raise ValueError(f"missing STAGE_CONFIGS[{stage_num}]")
    names = sorted(GeneratorRegistry.for_stage(stage_num, instantiate=False))
    domains = sorted({str(d) for d in cfg.allowed_domains})
    return StageRecord(
        stage_id=str(stage_num),
        parent=stage_num,
        category=category_for_parent(stage_num),
        name=cfg.name,
        description=cfg.description,
        deprecated=False,
        generators=names,
        has_generators=bool(names),
        domains=domains,
        mastery=cfg.mastery_threshold,
        min_steps=cfg.min_steps,
        max_steps=cfg.max_steps,
        doc_path=substage_doc_rel(str(stage_num), stage_num),
    )


def collect_substage(stage_id: str, deprecated: frozenset[str]) -> StageRecord:
    cfg = SUBSTAGE_CONFIGS[stage_id]
    try:
        names = sorted(GeneratorRegistry.for_stage(stage_id, instantiate=False))
    except Exception as exc:
        names = []
        err = f"registry lookup failed: {exc}"
        return StageRecord(
            stage_id=stage_id,
            parent=cfg.parent_stage,
            category=category_for_parent(cfg.parent_stage),
            name=cfg.name,
            description=cfg.description,
            deprecated=stage_id in deprecated,
            generators=names,
            has_generators=False,
            domains=sorted(str(d) for d in cfg.allowed_domains),
            mastery=cfg.mastery_threshold,
            min_steps=cfg.min_steps,
            max_steps=cfg.max_steps,
            allowed_operations=sorted(cfg.allowed_operations) if cfg.allowed_operations else None,
            sample_errors=[err],
            doc_path=substage_doc_rel(stage_id, cfg.parent_stage),
        )
    return StageRecord(
        stage_id=stage_id,
        parent=cfg.parent_stage,
        category=category_for_parent(cfg.parent_stage),
        name=cfg.name,
        description=cfg.description,
        deprecated=stage_id in deprecated,
        generators=names,
        has_generators=bool(names),
        domains=sorted(str(d) for d in cfg.allowed_domains),
        mastery=cfg.mastery_threshold,
        min_steps=cfg.min_steps,
        max_steps=cfg.max_steps,
        allowed_operations=sorted(cfg.allowed_operations) if cfg.allowed_operations else None,
        doc_path=substage_doc_rel(stage_id, cfg.parent_stage),
    )


def collect_all_records() -> list[StageRecord]:
    deprecated = _get_deprecated_stages()
    records: list[StageRecord] = []

    for stage_num in sorted(STAGE_CONFIGS):
        substages = get_substages(stage_num)
        if substages:
            if stage_num in (0, 1):
                records.append(collect_integer_stage(stage_num))
            for sid in substages:
                records.append(collect_substage(sid, deprecated))
        else:
            records.append(collect_integer_stage(stage_num))

    seen = {r.stage_id for r in records}
    for sid in sorted(SUBSTAGE_CONFIGS):
        if sid not in seen:
            records.append(collect_substage(sid, deprecated))
            seen.add(sid)

    records.sort(key=lambda r: _stage_sort_key(r.stage_id))
    return records


def pick_generator(record: StageRecord):
    if not record.generators:
        raise RuntimeError("no generators registered")
    name = record.generators[0]
    return name, GeneratorRegistry.get(name)


def render_sample(
    seed: int,
    formatter: ProblemFormatter,
    generator,
) -> tuple[str, str | None]:
    problem = generator.generate(_rng=random.Random(seed), difficulty=1.0)
    spun = WordSpinner(PHRASE_BANKS, seed=seed).spin_problem(problem)
    formatted = formatter.format(spun)
    return formatted.text, None


# Structure tokens / shorthand tags that Markdown HTML parsers treat as markup
# outside fenced code blocks (especially closing forms like </S>, <|/S|>).
_STRUCTURE_TOKEN_RE = re.compile(
    r"(?<!`)"
    r"(</?[SA]>|<\|/?[A-Za-z0-9]+\|>)"
    r"(?!`)"
)


def md_escape_structure_tokens(text: str) -> str:
    """Wrap structure tokens in backticks so Markdown does not eat them as HTML.

    Use for prose / table cells only. Sample bodies go in fenced code blocks,
    where raw tokens are safe and must keep their newlines.
    """
    return _STRUCTURE_TOKEN_RE.sub(r"`\1`", text)


def format_sample_block(index: int, text: str) -> str:
    """Emit one sample inside a fenced code block (preserves line breaks)."""
    body = text.rstrip()
    return "\n".join(["", f"## Sample {index}", "", "```text", body, "```", ""])


def write_substage_doc(record: StageRecord, samples: list[str], sample_count: int) -> None:
    path = DOCS_ROOT / record.doc_path
    path.parent.mkdir(parents=True, exist_ok=True)

    ops = ", ".join(record.allowed_operations) if record.allowed_operations else "all"
    gen_list = ", ".join(f"`{g}`" for g in record.generators) or "_none_"
    status = "deprecated" if record.deprecated else "active"

    cat = category_by_id(record.category)
    body = [
        f"# Stage {record.stage_id}: {record.name}",
        "",
        f"**Status:** {status} · **Category:** [{cat.title}](../README.md) · "
        f"**Parent band:** [{record.parent}](../README.md#stage-{record.parent})",
        "",
        md_escape_structure_tokens(record.description),
        "",
        "## Metadata",
        "",
        f"| Field | Value |",
        f"|-------|-------|",
        f"| Generators | {gen_list} |",
        f"| Domains | {', '.join(record.domains) or '—'} |",
        f"| Operations | {ops} |",
        f"| Mastery | {record.mastery} |",
        f"| Steps | {record.min_steps}–{record.max_steps} |",
        f"| Samples below | {len(samples)} / {sample_count} requested |",
        "",
        "## Samples",
        "",
        "_Formatted training text (question + scratchpad + answer) in fenced "
        "`text` code blocks. Seeds 0..N-1, difficulty=1.0._",
    ]

    if record.sample_errors:
        body.extend(["", "### Generation notes", ""])
        for err in record.sample_errors:
            body.append(f"- {err}")

    if samples:
        for i, sample in enumerate(samples, start=1):
            body.append(format_sample_block(i, sample))
    else:
        body.extend(["", "_No samples generated._"])

    body.append("")
    path.write_text("\n".join(body), encoding="utf-8")


def _md_cell(value: Any) -> str:
    """Escape pipe characters and structure tokens so table cells stay intact."""
    text = "—" if value is None or value == "" else str(value)
    text = md_escape_structure_tokens(text)
    return text.replace("|", "\\|").replace("\n", " ")


def write_manifest_md(records: list[StageRecord], sample_count: int) -> None:
    by_category: dict[str, list[StageRecord]] = {}
    for record in records:
        by_category.setdefault(record.category, []).append(record)

    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Stage Manifest",
        "",
        "Full inventory of curriculum substages. Generated by "
        "`scripts/generate_stage_glossary.py`.",
        "",
        f"- **Generated:** {generated}",
        f"- **Samples per stage:** {sample_count}",
        "- **Layout:** `{order:02d}-{category}/stage-{parent}/{stage_id}.md`",
        "- **Sources:** `src/olympiad_data/curriculum/stages.py`, "
        "`olympiad_data.generators`, "
        "`configs/curriculum/stage1_joint_then_full_warmup_all.yaml`",
        "",
        "[← Stage glossary index](README.md)",
        "",
        "## Totals",
        "",
        "| Metric | Count |",
        "|--------|------:|",
        f"| Substages | {len(records)} |",
        f"| With generators | {sum(1 for r in records if r.has_generators)} |",
        f"| Deprecated | {sum(1 for r in records if r.deprecated)} |",
        f"| Categories | {sum(1 for c in STAGE_CATEGORIES if c.id in by_category)} |",
        "",
        "## Categories",
        "",
        "| # | Category | Bands | Substages | Folder |",
        "|--:|----------|-------|----------:|--------|",
    ]

    for cat in STAGE_CATEGORIES:
        cat_records = by_category.get(cat.id, [])
        if not cat_records:
            continue
        parents_present = sorted({r.parent for r in cat_records})
        band_span = (
            f"{parents_present[0]}–{parents_present[-1]}"
            if len(parents_present) > 1
            else str(parents_present[0])
        )
        lines.append(
            f"| {cat.order} | [{cat.title}](#{cat.folder}) | {band_span} | "
            f"{len(cat_records)} | [`{cat.folder}/`]({cat.folder}/) |"
        )

    for cat in STAGE_CATEGORIES:
        cat_records = by_category.get(cat.id, [])
        if not cat_records:
            continue

        lines.extend(
            [
                "",
                f"## {cat.order}. {cat.title} {{#{cat.folder}}}",
                "",
                cat.description,
                "",
                f"Folder: [`{cat.folder}/`]({cat.folder}/README.md)",
                "",
            ]
        )

        by_parent: dict[int, list[StageRecord]] = {}
        for record in cat_records:
            by_parent.setdefault(record.parent, []).append(record)

        for parent in sorted(by_parent):
            parent_cfg = STAGE_CONFIGS.get(parent)
            title = parent_cfg.name if parent_cfg else f"Band {parent}"
            desc = parent_cfg.description if parent_cfg else ""
            lines.append(f"### Stage {parent}: {title}")
            lines.append("")
            if desc:
                lines.append(md_escape_structure_tokens(desc))
                lines.append("")
            lines.append(
                "| Substage | Name | Status | Domains | Ops | Mastery | Steps | Generators | Samples |"
            )
            lines.append(
                "|----------|------|--------|---------|-----|---------|-------|------------|---------|"
            )
            for rec in by_parent[parent]:
                status = (
                    "deprecated"
                    if rec.deprecated
                    else ("ok" if rec.has_generators else "no gen")
                )
                ops = (
                    ", ".join(rec.allowed_operations)
                    if rec.allowed_operations
                    else "all"
                )
                gens = ", ".join(f"`{g}`" for g in rec.generators) or "—"
                domains = ", ".join(rec.domains) or "—"
                steps = f"{rec.min_steps}–{rec.max_steps}"
                link = rec.doc_path or ""
                sample = (
                    "—"
                    if rec.deprecated and not rec.has_generators
                    else f"[view]({link})"
                )
                lines.append(
                    "| "
                    + " | ".join(
                        [
                            f"[{_md_cell(rec.stage_id)}]({link})",
                            _md_cell(rec.name),
                            status,
                            _md_cell(domains),
                            _md_cell(ops),
                            _md_cell(rec.mastery),
                            steps,
                            gens,
                            sample,
                        ]
                    )
                    + " |"
                )
            lines.append("")

    lines.append("")
    out = DOCS_ROOT / "manifest.md"
    out.write_text("\n".join(lines), encoding="utf-8")

    legacy_yaml = DOCS_ROOT / "manifest.yaml"
    if legacy_yaml.exists():
        legacy_yaml.unlink()


def _legacy_band_doc(parent: int) -> str | None:
    return {2: "../../stage2-arithmetic.md", 3: "../../stage3-fractions.md"}.get(parent)


def write_category_readmes(records: list[StageRecord]) -> None:
    by_category: dict[str, list[StageRecord]] = {}
    for record in records:
        by_category.setdefault(record.category, []).append(record)

    for cat in STAGE_CATEGORIES:
        cat_records = by_category.get(cat.id, [])
        if not cat_records:
            continue

        by_parent: dict[int, list[StageRecord]] = {}
        for record in cat_records:
            by_parent.setdefault(record.parent, []).append(record)

        lines = [
            f"# {cat.title}",
            "",
            cat.description,
            "",
            f"Parent bands: {', '.join(str(p) for p in cat.parents if p in by_parent)}",
            "",
            "[← Stage glossary index](../README.md)",
            "",
        ]

        for parent in sorted(by_parent):
            parent_cfg = STAGE_CONFIGS.get(parent)
            title = parent_cfg.name if parent_cfg else f"Band {parent}"
            desc = parent_cfg.description if parent_cfg else ""
            active = [r for r in by_parent[parent] if not r.deprecated]
            lines.append(f"## Stage {parent}: {title} {{#stage-{parent}}}")
            lines.append("")
            if desc:
                lines.append(md_escape_structure_tokens(desc))
                lines.append("")
            legacy = _legacy_band_doc(parent)
            if legacy:
                lines.append(f"Detailed band doc: [{legacy}]({legacy})")
                lines.append("")
            lines.append(
                f"_{len(active)} active substages · folder [`stage-{parent}/`](stage-{parent}/)_"
            )
            lines.append("")
            lines.append("| Substage | Name | Status | Generators | Samples |")
            lines.append("|----------|------|--------|------------|---------|")
            for rec in by_parent[parent]:
                status = "deprecated" if rec.deprecated else ("ok" if rec.has_generators else "no gen")
                gen_n = len(rec.generators)
                link = rec.doc_path or ""
                rel = link.split("/", 1)[-1] if link else link
                sample_link = "—" if rec.deprecated and not rec.has_generators else f"[view]({rel})"
                lines.append(
                    f"| [{rec.stage_id}]({rel}) | {rec.name} | {status} | {gen_n} | {sample_link} |"
                )
            lines.append("")

        cat_dir = DOCS_ROOT / cat.folder
        cat_dir.mkdir(parents=True, exist_ok=True)
        (cat_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")


def write_readme(records: list[StageRecord], sample_count: int) -> None:
    by_category: dict[str, list[StageRecord]] = {}
    for record in records:
        by_category.setdefault(record.category, []).append(record)

    lines = [
        "# Stage Glossary",
        "",
        "Manifest of all curriculum substages with links to sample docs (~"
        f"{sample_count} formatted examples each). Generated by "
        "`scripts/generate_stage_glossary.py`.",
        "",
        "Layout: **`NN-category/stage-{parent}/{substage}.md`** — eleven numbered curriculum "
        "categories in training order (not eighty-eight top-level band folders).",
        "",
        "Full substage inventory: [manifest.md](manifest.md)",
        "",
        "## Totals",
        "",
        "| Metric | Count |",
        "|--------|------:|",
        f"| Substages listed | {len(records)} |",
        f"| With generators | {sum(1 for r in records if r.has_generators)} |",
        f"| Deprecated (split into children) | {sum(1 for r in records if r.deprecated)} |",
        f"| Categories | {sum(1 for c in STAGE_CATEGORIES if c.id in by_category)} |",
        "",
        "## Categories",
        "",
        "| Category | Bands | Substages | Index |",
        "|----------|-------|----------:|-------|",
    ]

    for cat in STAGE_CATEGORIES:
        cat_records = by_category.get(cat.id, [])
        if not cat_records:
            continue
        parents_present = sorted({r.parent for r in cat_records})
        band_span = f"{parents_present[0]}–{parents_present[-1]}" if len(parents_present) > 1 else str(parents_present[0])
        lines.append(
            f"| [{cat.title}]({cat.folder}/README.md) | {band_span} | {len(cat_records)} | "
            f"[`{cat.folder}/`]({cat.folder}/) |"
        )

    lines.extend(
        [
            "",
            "## Regenerating",
            "",
            "```bash",
            "PYTHONPATH=src python scripts/generate_stage_glossary.py --all --clean",
            "```",
            "",
            "Single category or band:",
            "",
            "```bash",
            "PYTHONPATH=src python scripts/generate_stage_glossary.py --category core-skills",
            "PYTHONPATH=src python scripts/generate_stage_glossary.py --parent 2",
            "```",
            "",
        ]
    )

    (DOCS_ROOT / "README.md").write_text("\n".join(lines), encoding="utf-8")


def clean_old_layout() -> None:
    """Remove legacy band-NN/, unnumbered, and renamed category folders."""
    if not DOCS_ROOT.exists():
        return
    unnumbered = {cat.id for cat in STAGE_CATEGORIES}
    # Prior folder names that may linger after a rename.
    retired_folders = {
        "foundation",
        "01-foundation",
        *unnumbered,
    }
    current = {cat.folder for cat in STAGE_CATEGORIES}
    removed = 0
    for path in DOCS_ROOT.iterdir():
        if not path.is_dir():
            continue
        if path.name.startswith("band-") or path.name in retired_folders:
            if path.name in current:
                continue
            shutil.rmtree(path)
            removed += 1
    if removed:
        print(f"Removed {removed} legacy stage doc directories", flush=True)


def generate_samples_for_record(
    record: StageRecord,
    sample_count: int,
    formatter: ProblemFormatter,
) -> list[str]:
    if record.deprecated:
        record.sample_errors.append("deprecated parent — use child substages for samples")
        return []
    if not record.has_generators:
        record.sample_errors.append("no generators registered")
        return []

    samples: list[str] = []
    try:
        _, generator = pick_generator(record)
    except Exception as exc:
        record.sample_errors.append(f"generator load failed: {exc}")
        return []

    for seed in range(sample_count):
        try:
            text, _ = render_sample(seed, formatter, generator)
            samples.append(text)
        except Exception as exc:
            record.sample_errors.append(f"seed {seed}: {type(exc).__name__}: {exc}")
            if len(record.sample_errors) >= 5:
                record.sample_errors.append("(further errors suppressed)")
                break
    return samples


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--samples", type=int, default=10, help="samples per substage")
    ap.add_argument("--parent", type=int, action="append", help="limit to parent band(s)")
    ap.add_argument(
        "--category",
        action="append",
        help="limit to category id(s): foundation, core-skills, geometry, ...",
    )
    ap.add_argument("--all", action="store_true", help="all substages (default when no filter)")
    ap.add_argument(
        "--clean",
        action="store_true",
        help="remove legacy band-NN/ folders before writing",
    )
    ap.add_argument(
        "--include-deprecated-samples",
        action="store_true",
        help="also generate sample docs for deprecated parent substages",
    )
    ap.add_argument(
        "--manifest-only",
        action="store_true",
        help="write README + manifest.md only, skip sample docs",
    )
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    if not args.parent and not args.all and not args.manifest_only:
        args.all = True

    all_records = collect_all_records()
    write_targets = all_records
    if args.category:
        allowed_cats = set()
        for cat_id in args.category:
            allowed_cats.add(category_by_id(cat_id).id)
        write_targets = [r for r in write_targets if r.category in allowed_cats]
    if args.parent:
        allowed = set(args.parent)
        write_targets = [r for r in write_targets if r.parent in allowed]

    DOCS_ROOT.mkdir(parents=True, exist_ok=True)
    if args.clean:
        clean_old_layout()

    formatter = ProblemFormatter(format_mode="structured")

    total = len(write_targets)
    failures = 0
    for i, record in enumerate(write_targets, start=1):
        print(f"[{i}/{total}] {record.stage_id} {record.name}", flush=True)
        samples: list[str] = []
        if not args.manifest_only:
            if record.deprecated and not args.include_deprecated_samples:
                record.sample_errors.append("deprecated parent — use child substages for samples")
                samples = []
            else:
                samples = generate_samples_for_record(record, args.samples, formatter)
            if record.has_generators and not record.deprecated and len(samples) < args.samples:
                failures += 1
            write_substage_doc(record, samples, args.samples)

    write_manifest_md(all_records, args.samples)
    write_category_readmes(all_records)
    write_readme(all_records, args.samples)

    if args.manifest_only:
        print(
            f"\nWrote manifest for {len(all_records)} substages under {DOCS_ROOT}",
            flush=True,
        )
    else:
        print(
            f"\nWrote {total} sample doc(s); manifest covers {len(all_records)} "
            f"substages under {DOCS_ROOT}",
            flush=True,
        )
    if failures:
        print(f"WARNING: {failures} stages produced fewer than {args.samples} samples", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
