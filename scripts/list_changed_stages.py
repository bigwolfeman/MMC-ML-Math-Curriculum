"""Which substages does a range of commits actually change the DATA of?

WHY NOT `git diff --name-only`
------------------------------
Two failure directions, both measured on the 2026-08-01 repair pass:

* **Over-counting.** Attributing a stage to its generator's source file marks
  every stage in that file as changed, including the ones a comment-only or
  one-lane edit never touched. File attribution said 489 stages; 445 moved.
* **Under-counting, which is worse.** A shared module moves stages whose own
  generator file is untouched. `language/banks/queries.py`, `trace_dsl.py` and
  `core/symbol_spin.py` are all like this. Band 5 had ZERO changed generator
  files on that pass and 31 changed stages.

So this compares what the generators EMIT, on both sides, at the same seeds.

WHY THE SPINNER IS IN THE LOOP
------------------------------
`Problem.question_template` still holds `{{FIND_QUERY}}`-style slots; the
spinner and the query banks decide what the model actually reads. Hashing the
raw template reported 317 changed stages against the spun 445 -- the 128-stage
gap was entirely bands 2/4/5/6/34, i.e. the query-bank repair. A retrain list
built from the raw template would have missed a third of the work.

DIFFICULTY IS PINNED AT 1.0
---------------------------
`normalize_generation_difficulty` pins training to 1.0. Sampling at 0.5 is a
fiction that has already hidden two defects from two separate audits.

USAGE
-----
    ./.venv/bin/python scripts/list_changed_stages.py \\
        --base 746908a^ --out configs/curriculum/repair_stages.txt

Writes one stage id per line, sorted, with a provenance header. `--draws`
trades runtime for the chance of catching a change that only fires on a rare
instance; 24 takes ~40s a side.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def fingerprint(draws: int) -> dict[str, str]:
    """Hash of (spun question, trace, answer) over fixed seeds, per substage."""
    sys.path.insert(0, str(Path.cwd() / "src"))
    import olympiad_data.generators  # noqa: F401  registers every generator
    from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
    from olympiad_data.generators.registry import GeneratorRegistry
    from olympiad_data.language import PHRASE_BANKS
    from olympiad_data.language.spinner import WordSpinner

    result: dict[str, str] = {}
    for stage in sorted(SUBSTAGE_CONFIGS):
        try:
            names = sorted(GeneratorRegistry.for_stage(stage, instantiate=False))
        except Exception as exc:  # a stage whose registry lookup itself moved
            result[stage] = f"ERR:{type(exc).__name__}"
            continue
        if not names:
            result[stage] = "NOGEN"
            continue
        digest = hashlib.blake2b(digest_size=16)
        digest.update("|".join(names).encode())
        for name in names:
            try:
                generator = GeneratorRegistry.get(name)
            except Exception as exc:
                digest.update(f"GETERR:{type(exc).__name__}".encode())
                continue
            for seed in range(draws):
                try:
                    problem = generator.generate(
                        _rng=random.Random(seed), difficulty=1.0
                    )
                    spun = WordSpinner(PHRASE_BANKS, seed=seed).spin_problem(problem)
                    digest.update(str(spun.question).encode("utf-8", "replace"))
                    digest.update(b"\x00")
                    digest.update(
                        "\n".join(s.content for s in problem.steps).encode(
                            "utf-8", "replace"
                        )
                    )
                    digest.update(b"\x00")
                    digest.update(str(problem.answer).encode("utf-8", "replace"))
                    digest.update(b"\x01")
                except Exception as exc:
                    # A generator that RAISES on one side and not the other is a
                    # change, and a loud one -- fold the type into the hash
                    # rather than skipping the stage.
                    digest.update(
                        f"GENERR:{type(exc).__name__}:{exc}".encode("utf-8", "replace")
                    )
        result[stage] = digest.hexdigest()
    return result


def fingerprint_at(revision: str, draws: int, python: Path) -> dict[str, str]:
    """Fingerprint a revision in a throwaway worktree, using THIS interpreter."""
    with tempfile.TemporaryDirectory(prefix="stagefp-") as tmp:
        tree = Path(tmp) / "tree"
        subprocess.run(
            ["git", "worktree", "add", "--detach", str(tree), revision],
            cwd=PROJECT_ROOT, check=True, capture_output=True,
        )
        try:
            out = Path(tmp) / "fp.json"
            subprocess.run(
                [str(python), str(Path(__file__).resolve()), "--emit", str(out),
                 "--draws", str(draws)],
                cwd=tree, check=True,
            )
            return json.loads(out.read_text())
        finally:
            subprocess.run(
                ["git", "worktree", "remove", "--force", str(tree)],
                cwd=PROJECT_ROOT, check=False, capture_output=True,
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="revision to compare against, e.g. 746908a^")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--draws", type=int, default=24)
    parser.add_argument("--out", type=Path)
    parser.add_argument(
        "--schedule",
        type=Path,
        default=PROJECT_ROOT / "configs/curriculum/stage1_joint_then_full_warmup_all.yaml",
        help=(
            "curriculum yaml whose composed schedule bounds the output. A stage "
            "can change and still be unreachable -- 12 of the 2026-08-01 445 "
            "were DEPRECATED, so their repair was real and will never be "
            "trained. Dropped and reported, never silently."
        ),
    )
    parser.add_argument("--no-schedule-filter", action="store_true")
    parser.add_argument("--emit", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.emit is not None:  # re-entrant call from inside a worktree
        args.emit.write_text(json.dumps(fingerprint(args.draws)))
        return 0
    if not args.base:
        parser.error("--base is required")

    python = Path(sys.executable).resolve()
    print(f"[*] fingerprinting {args.base} ...", file=sys.stderr)
    base = fingerprint_at(args.base, args.draws, python)
    print(f"[*] fingerprinting {args.head} ...", file=sys.stderr)
    head = fingerprint_at(args.head, args.draws, python)

    changed = sorted(k for k in head if k in base and head[k] != base[k])
    added = sorted(k for k in head if k not in base)
    removed = sorted(k for k in base if k not in head)
    unchanged = [k for k in head if k in base and head[k] == base[k]]
    stages = sorted(set(changed) | set(added))

    print(f"    changed   {len(changed)}")
    print(f"    new       {len(added)}")
    print(f"    removed   {len(removed)}  {removed[:10]}")
    print(f"    unchanged {len(unchanged)}")

    unschedulable: list[str] = []
    if not args.no_schedule_filter:
        sys.path.insert(0, str(PROJECT_ROOT / "src"))
        import yaml

        import olympiad_data.generators  # noqa: F401
        from olympiad_data.curriculum.schedule_compose import (
            compose_schedule_fragments,
            real_sample_stages,
        )

        curriculum = yaml.safe_load(args.schedule.read_text(encoding="utf-8"))
        composed = compose_schedule_fragments(
            curriculum["schedule_fragments"],
            config_root=args.schedule.resolve().parent.parent,
            stage1_id=curriculum["stage1"]["stage_id"],
            prestage_warmup=curriculum.get("prestage_warmup"),
            expand_bundles=bool(curriculum.get("expand_bundles", False)),
        )
        schedulable = set(real_sample_stages(composed))
        unschedulable = [s for s in stages if s not in schedulable]
        stages = [s for s in stages if s in schedulable]
        if unschedulable:
            print(
                f"    DROPPED   {len(unschedulable)} changed but not in "
                f"{args.schedule.name} (deprecated / retired / no fragment): "
                f"{unschedulable}"
            )
    print(f"    RETRAIN   {len(stages)}")

    if args.out:
        header = (
            f"# Substages whose generated data changed between {args.base} and\n"
            f"# {args.head}, measured by scripts/list_changed_stages.py at\n"
            f"# difficulty 1.0 over {args.draws} seeds per generator, comparing the\n"
            f"# SPUN question, the trace and the answer.\n"
            f"#\n"
            f"# {len(changed)} changed + {len(added)} new, minus "
            f"{len(unschedulable)} unschedulable = {len(stages)}; "
            f"{len(unchanged)} unchanged.\n"
            + (
                f"# Changed but NOT trainable (absent from {args.schedule.name}):\n"
                f"#   {', '.join(unschedulable)}\n"
                if unschedulable else ""
            )
            + f"# Regenerate rather than hand-edit.\n"
        )
        args.out.write_text(header + "\n".join(stages) + "\n")
        print(f"    wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
