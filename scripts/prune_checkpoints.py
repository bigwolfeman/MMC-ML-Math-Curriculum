"""Dry-run (by default) retention audit and pruner for checkpoints/.

WHY THIS SCRIPT EXISTS
-----------------------
As of 2026-09-14 ``checkpoints/`` + ``checkpoint-blueberry-stage-2/`` hold
~479 GB across 682 files and the data disk is 95% full with 92 GB free. This
is the largest reclaimable thing on the machine. Deleting a training
checkpoint is irreversible, so the default -- and only unguarded -- behaviour
of this script is to REPORT what a retention policy would remove. Nothing is
deleted unless both ``--execute`` and ``--yes-i-have-read-the-dry-run`` are
passed, and even then a hardcoded and dynamically-computed protected-path set
is checked before every deletion.

RELATIONSHIP TO ``prune_periodic_checkpoints``
-----------------------------------------------
``src/olympiad_data/training/checkpoint_io.py::prune_periodic_checkpoints`` is
the existing, tested (``tests/training/test_checkpoint_io.py``), already-wired
policy (called live from ``train_olympiad.py`` on every checkpoint save,
default ``keep_last=5 keep_every_steps=100000`` from
``configs/trainer/seed_bf16.yaml``). This script does not invent a second
policy. It:

1. Uses that exact function, unmodified, for the real deletion path
   (``--execute``), so the bytes that actually get removed always go through
   the tested production code.
2. For the dry-run preview it CANNOT call that function directly, because
   ``prune_periodic_checkpoints`` deletes unconditionally the moment it is
   called -- it has no ``dry_run`` parameter, and this script is not permitted
   to add one (this file is the only thing its author owns in this change).
   So ``_select_removable`` below mirrors that function's selection algorithm
   (same regex, imported from ``checkpoint_io`` so the pattern itself cannot
   drift; same "keep newest ``keep_last`` plus every ``keep_every_steps``"
   arithmetic, transcribed by hand) to compute the same removal set without
   touching the filesystem. If ``prune_periodic_checkpoints`` ever changes its
   selection math, this mirror must be updated to match, or the dry-run
   preview and the real ``--execute`` behaviour will disagree -- the pre-flight
   check in ``_execute`` re-derives the removal set with this same mirror
   immediately before calling the real function specifically to catch that
   class of drift before it can delete anything unexpected.

WHY IT ALSO OPERATES ONE-DIRECTORY-AT-A-TIME, NON-RECURSIVELY
----------------------------------------------------------------
``prune_periodic_checkpoints`` uses ``Path.iterdir()``, which does not
recurse. Production only ever calls it with one specific run's checkpoint
directory. This script keeps that contract: each top-level run directory
under a root (plus the root itself, for the files sitting loose directly in
``checkpoints/``) is scanned independently. A handful of files that live one
level deeper still (``checkpoints/morph_forget_run/stale_hdd_run/*.pt``, 4
files as of the 2026-09-14 census) are therefore out of scope for both the
report and any deletion, exactly as they are out of scope for the production
call site today.

SCOPE OF WHAT CAN EVER BE DELETED
-------------------------------------
``prune_periodic_checkpoints`` only ever matches ``step_N.pt`` (a regex
``fullmatch``). Every ``final_step_*.pt``, ``completed_stage_*.pt``,
``timeout_stage_*.pt``, ``*.migrated.pt``, ``*rollback*.pt`` and
``stage1_tokens_*.pt`` file is already outside its reach by construction --
this script does not widen that scope. The protected-path set below exists
for defense in depth on top of that, not because those files would otherwise
be at risk.

USAGE
-----
    ./.venv/bin/python scripts/prune_checkpoints.py                      # dry run, defaults
    ./.venv/bin/python scripts/prune_checkpoints.py --keep-last 3 --keep-every-steps 1000000
    ./.venv/bin/python scripts/prune_checkpoints.py --execute --yes-i-have-read-the-dry-run
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

# Reuse the compiled pattern so the dry-run mirror and the production
# function can never disagree on what counts as a "periodic" checkpoint name.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from olympiad_data.training.checkpoint_io import (  # noqa: E402
    _PERIODIC_CHECKPOINT_RE,
    prune_periodic_checkpoints,
)

# ---------------------------------------------------------------------------
# Protected paths -- never deleted, checked loudly even though most of these
# do not match the periodic-checkpoint regex and so are already unreachable
# by this tool's selection logic.
#
# Paths are relative to the repository root; this script assumes it is run
# from there (matching every other checkpoint-directory script in scripts/).
# ---------------------------------------------------------------------------
STATIC_PROTECTED_PATHS: tuple[str, ...] = (
    # git-LFS tracked; the reference seed for every equivalence gate.
    "checkpoints/morph_seed_d512_repair_rerun_v2/final_step_13811201.migrated.pt",
    # git-LFS tracked.
    "checkpoints/completed_stage_3.15.4_step_952001.pt",
    # Named literally by tests/rl/test_morph_adapter_smoke.py.
    "checkpoints/morph_seed_512_math/final_step_618453_v3nlp_vc13697.migrated.pt",
    # Named literally by tests/models/test_vocab_expand.py.
    "checkpoints/morph_seed_2x_d384/final_step_2201.pt",
    # Produced today (2026-09-14) by the Spec-01 checkpoint-trainer-config
    # migration; re-deriving it means re-running the migration script.
    "checkpoint-blueberry-stage-2/final_step_261201.migrated.pt",
    "checkpoints/morph_seed_512/step_40000.migrated.pt",
    "checkpoints/morph_seed_768_prelude/completed_stage_2_step_3001.migrated.pt",
)

DEFAULT_ROOTS: tuple[str, ...] = ("checkpoints", "checkpoint-blueberry-stage-2")


@dataclass(frozen=True)
class DirectoryPlan:
    directory: Path
    removable: tuple[Path, ...]
    retained: tuple[Path, ...]
    protected_hits: tuple[Path, ...]


def _select_removable(
    directory: Path, *, keep_last: int, keep_every_steps: int
) -> tuple[list[Path], list[Path]]:
    """Mirror of ``prune_periodic_checkpoints``'s selection math, read-only.

    Returns ``(removable, retained)`` for the ``step_N.pt`` files directly in
    ``directory``. Never touches the filesystem beyond listing it.
    """
    periodic: list[tuple[int, Path]] = []
    for path in directory.iterdir():
        if not path.is_file():
            continue
        match = _PERIODIC_CHECKPOINT_RE.fullmatch(path.name)
        if match is not None:
            periodic.append((int(match.group(1)), path))
    periodic.sort(key=lambda item: item[0])

    retained = {path for _, path in periodic[-keep_last:]}
    retained.update(
        path for step, path in periodic if step % keep_every_steps == 0
    )
    removable = [path for _, path in periodic if path not in retained]
    return removable, sorted(retained)


def _discover_directories(roots: list[Path]) -> list[Path]:
    """One entry for the root itself (loose files) plus each immediate subdir."""
    directories: list[Path] = []
    for root in roots:
        if not root.is_dir():
            continue
        directories.append(root)
        for child in sorted(root.iterdir()):
            if child.is_dir():
                directories.append(child)
    return directories


def _newest_file_per_directory(directories: list[Path]) -> set[Path]:
    """The single most-recently-modified ``.pt`` file in each directory.

    A run that looks dead by every other signal can still be the one someone
    means to resume tomorrow. This is a blanket, self-updating safety net for
    that case -- computed at run time rather than hardcoded, so it does not
    go stale as training continues.
    """
    newest: set[Path] = set()
    for directory in directories:
        candidates = [p for p in directory.glob("*.pt") if p.is_file()]
        if candidates:
            newest.add(max(candidates, key=lambda p: p.stat().st_mtime))
    return newest


def _load_protected_paths(
    roots: list[Path], directories: list[Path], extra_file: Path | None
) -> set[Path]:
    protected: set[Path] = set()
    for rel in STATIC_PROTECTED_PATHS:
        resolved = Path(rel).resolve()
        protected.add(resolved)
        if not resolved.exists():
            print(
                f"[!] protected path listed but not found on disk: {rel} "
                "(not an error -- just confirm this wasn't already moved)",
                file=sys.stderr,
            )
    protected |= {p.resolve() for p in _newest_file_per_directory(directories)}
    if extra_file is not None:
        for line in extra_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                protected.add(Path(line).resolve())
    return protected


def build_plan(
    directories: list[Path],
    *,
    keep_last: int,
    keep_every_steps: int,
    protected: set[Path],
) -> list[DirectoryPlan]:
    plans: list[DirectoryPlan] = []
    for directory in directories:
        removable, retained = _select_removable(
            directory, keep_last=keep_last, keep_every_steps=keep_every_steps
        )
        removable_resolved = [(p, p.resolve()) for p in removable]
        protected_hits = tuple(
            p for p, resolved in removable_resolved if resolved in protected
        )
        safe_removable = tuple(
            p for p, resolved in removable_resolved if resolved not in protected
        )
        plans.append(
            DirectoryPlan(
                directory=directory,
                removable=safe_removable,
                retained=tuple(retained),
                protected_hits=protected_hits,
            )
        )
    return plans


def _print_report(plans: list[DirectoryPlan], *, keep_last: int, keep_every_steps: int) -> None:
    print(
        f"=== DRY RUN -- policy keep_last={keep_last} "
        f"keep_every_steps={keep_every_steps:,} ==="
    )
    print("Nothing is deleted by this report. Pass --execute --yes-i-have-read-the-dry-run to delete.\n")

    grand_total_bytes = 0
    grand_total_files = 0
    for plan in plans:
        if not plan.removable and not plan.protected_hits:
            continue
        dir_bytes = sum(p.stat().st_size for p in plan.removable)
        grand_total_bytes += dir_bytes
        grand_total_files += len(plan.removable)
        print(f"{plan.directory}/  ({len(plan.removable)} files, {dir_bytes / 1e9:.2f} GB)")
        for p in sorted(plan.removable, key=lambda x: x.name):
            print(f"    would remove  {p.name:<45} {p.stat().st_size / 1e9:6.2f} GB")
        if plan.protected_hits:
            print(f"    ** {len(plan.protected_hits)} file(s) in this directory's removal set "
                  "are PROTECTED and were SKIPPED: **")
            for p in plan.protected_hits:
                print(f"       SKIPPED (protected): {p.name}")
        running_gb = grand_total_bytes / 1e9
        print(f"    -- running total across all directories so far: {running_gb:.2f} GB --\n")

    print(
        f"TOTAL: {grand_total_files} files, {grand_total_bytes / 1e9:.2f} GB "
        f"would be reclaimed under this policy."
    )


def _execute(
    plans: list[DirectoryPlan],
    *,
    keep_last: int,
    keep_every_steps: int,
    protected: set[Path],
) -> None:
    """Delete for real, through the production function, one directory at a time.

    Recomputes the removal set immediately before each call so a change in
    ``prune_periodic_checkpoints`` between the dry-run preview and this call
    cannot silently delete something the preview never showed.
    """
    total_removed_bytes = 0
    total_removed_files = 0
    for plan in plans:
        removable, _retained = _select_removable(
            plan.directory, keep_last=keep_last, keep_every_steps=keep_every_steps
        )
        unsafe = [p for p in removable if p.resolve() in protected]
        if unsafe:
            names = ", ".join(p.name for p in unsafe)
            raise RuntimeError(
                f"refusing to prune {plan.directory}: re-derived removal set "
                f"includes protected file(s) [{names}] that the dry-run preview "
                "did not show as protected -- checkpoint_io.py's selection "
                "logic has likely changed since this script's mirror was "
                "written. Aborting before deleting anything in this directory."
            )
        before_names = {p.name for p in removable}
        # Sizes must be read before deletion -- stat() on an already-unlinked
        # path raises FileNotFoundError.
        predicted_bytes = sum(p.stat().st_size for p in removable)
        removed = prune_periodic_checkpoints(
            plan.directory, keep_last=keep_last, keep_every_steps=keep_every_steps
        )
        removed_names = {p.name for p in removed}
        if removed_names != before_names:
            raise RuntimeError(
                f"prune_periodic_checkpoints removed a different set than "
                f"predicted in {plan.directory}: predicted {before_names}, actual "
                f"{removed_names}. Stopping immediately."
            )
        total_removed_files += len(removed)
        total_removed_bytes += predicted_bytes
        if removed:
            print(f"[*] {plan.directory}: removed {len(removed)} file(s), "
                  f"{predicted_bytes / 1e9:.2f} GB")

    print(f"\nExecuted. Removed {total_removed_files} file(s), "
          f"{total_removed_bytes / 1e9:.2f} GB total.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--root",
        action="append",
        dest="roots",
        default=None,
        help=f"Checkpoint root to scan (repeatable). Default: {DEFAULT_ROOTS}",
    )
    parser.add_argument("--keep-last", type=int, default=5,
                         help="Keep the newest N step_N.pt files per directory (default 5, "
                              "matches configs/trainer/seed_bf16.yaml production default).")
    parser.add_argument("--keep-every-steps", type=int, default=100_000,
                         help="Also keep any step_N.pt where N is a multiple of this "
                              "(default 100000, matches production default).")
    parser.add_argument("--protect-file", type=Path, default=None,
                         help="Optional file of extra newline-separated protected paths.")
    parser.add_argument("--execute", action="store_true",
                         help="Actually delete. Requires --yes-i-have-read-the-dry-run too.")
    parser.add_argument("--yes-i-have-read-the-dry-run", action="store_true",
                         dest="confirmed",
                         help="Second, explicit confirmation required alongside --execute.")
    args = parser.parse_args()

    if args.execute and not args.confirmed:
        parser.error(
            "--execute requires --yes-i-have-read-the-dry-run as well. "
            "Run without --execute first and read what it prints."
        )
    if args.confirmed and not args.execute:
        parser.error("--yes-i-have-read-the-dry-run without --execute does nothing; add --execute.")

    roots = [Path(r) for r in (args.roots or DEFAULT_ROOTS)]
    directories = _discover_directories(roots)
    protected = _load_protected_paths(roots, directories, args.protect_file)
    plans = build_plan(
        directories,
        keep_last=args.keep_last,
        keep_every_steps=args.keep_every_steps,
        protected=protected,
    )

    if not args.execute:
        _print_report(plans, keep_last=args.keep_last, keep_every_steps=args.keep_every_steps)
        return

    _execute(
        plans,
        keep_last=args.keep_last,
        keep_every_steps=args.keep_every_steps,
        protected=protected,
    )


if __name__ == "__main__":
    main()
