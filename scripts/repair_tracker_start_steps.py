"""Disarm completion timeouts that a buggy rollback primed to fire on entry.

WHAT WENT WRONG
---------------
Before 2026-07-26, ``scripts/rollback_curriculum_stage.py`` wrote
``tracker["start_step"] = step`` for every stage at/after the rollback target
instead of ``None``. ``steps_in_stage`` is DERIVED (``step - start_step``,
completion.py:185), so every not-yet-reached stage believed it had begun at the
rollback step. Each one's timeout then fired on its FIRST step::

    Timeout: 140733 steps in stage (limit: 100000)

That killed the d512 run one step after it graduated into
``bundle.35.discrete_structures.warmup``. 37 armed bundle warmups, bands 33-70,
were primed identically.

The rollback script is fixed. This repairs checkpoints it already wrote, so a
run can resume WITHOUT rewinding the curriculum again and discarding the
training done since.

WHAT IT CHANGES (and nothing else)
----------------------------------
For trackers that are BOTH:
  * stamped at exactly ``--stamped-at`` (the bogus origin), and
  * at or after the checkpoint's current stage in the schedule -- i.e. not yet
    entered in this walk, so they have no real history to lose,

it sets ``start_step = None`` (the "not yet entered" sentinel) and
``steps_in_stage = 0``. Nothing else is touched: not weights, not optimizer
state, not ``global_step``, not the curriculum position, not any tracker's
mode/target/timeout policy, and not any stage the run has already walked.

Trackers BEHIND the current stage keep their stamped origin. It is wrong, but
it is spent history for stages that will not be re-entered, and rewriting it
would fabricate a timeline rather than repair one.

The input file is never modified -- the result is written to a new path.

USAGE
-----
    ./.venv/bin/python scripts/repair_tracker_start_steps.py \\
        --checkpoint checkpoints/<run>/timeout_stage_<...>.pt \\
        --curriculum configs/curriculum/stage1_joint_then_full_warmup_all.yaml \\
        --stamped-at 5261669

Add ``--apply`` to write. Without it the script only reports what it would do.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import torch  # noqa: E402
import yaml  # noqa: E402

from olympiad_data.curriculum.schedule_compose import compose_schedule_fragments  # noqa: E402


def scheduled_stage_ids(curriculum_path: Path) -> list[str]:
    """The runtime schedule, in order, exactly as training composes it."""
    curriculum = yaml.safe_load(curriculum_path.read_text())
    schedule = compose_schedule_fragments(
        curriculum["schedule_fragments"],
        config_root=curriculum_path.parent.parent,
        stage1_id=curriculum["stage1"]["stage_id"],
        prestage_warmup=curriculum.get("prestage_warmup"),
        expand_bundles=bool(curriculum.get("expand_bundles", False)),
    )
    return [str(stage["stage_id"]) for stage in schedule]


def plan_repair(
    trackers: dict,
    order: list[str],
    current_stage: str,
    stamped_at: int,
) -> tuple[list[str], list[str]]:
    """Return (to_repair, armed_but_behind) stage ids.

    ``to_repair`` is the set that would insta-timeout: stamped at the bogus
    origin and not yet entered. ``armed_but_behind`` is reported so the operator
    can see what was deliberately left alone.
    """
    if current_stage not in order:
        raise ValueError(
            f"checkpoint stage {current_stage!r} is not in the composed schedule; "
            f"the wrong --curriculum was almost certainly passed"
        )
    cut = order.index(current_stage)
    ahead = set(order[cut:])

    to_repair, behind = [], []
    for stage in order:
        tracker = trackers.get(stage)
        if tracker is None or tracker.get("start_step") != stamped_at:
            continue
        (to_repair if stage in ahead else behind).append(stage)
    return to_repair, behind


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--curriculum", required=True, type=Path,
                        help="the curriculum yaml the run was launched with")
    parser.add_argument("--stamped-at", required=True, type=int,
                        help="the bogus origin step written by the old rollback")
    parser.add_argument("--out", type=Path,
                        help="output path (default: <checkpoint>.trackerfix.pt)")
    parser.add_argument("--apply", action="store_true",
                        help="actually write the output file")
    args = parser.parse_args()

    order = scheduled_stage_ids(args.curriculum)
    ckpt = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    trackers = ckpt["completion_trackers"]
    current = str(ckpt["curriculum_state"]["current_stage"])

    to_repair, behind = plan_repair(trackers, order, current, args.stamped_at)
    armed = [s for s in to_repair if trackers[s].get("timeout_steps") is not None]
    step = int(ckpt["global_step"])

    print(f"checkpoint      {args.checkpoint}")
    print(f"global_step     {step:,}  (unchanged -- weights are not touched)")
    print(f"current_stage   {current}  (unchanged -- this is not a rollback)")
    print(f"bogus origin    {args.stamped_at:,}  "
          f"-> elapsed since: {step - args.stamped_at:,} steps")
    print(f"schedule        {len(order)} stages")
    print(f"stamped ahead   {len(to_repair)} trackers at/after {current} "
          f"-> start_step cleared to None")
    print(f"  of which ARMED with a timeout: {len(armed)}  "
          f"<- these are the ones that would kill the run")
    for stage in armed[:12]:
        t = trackers[stage]
        print(f"                  {stage:<52} timeout={t.get('timeout_steps'):,}")
    if len(armed) > 12:
        print(f"                  ... and {len(armed) - 12} more")
    print(f"stamped behind  {len(behind)} trackers before {current} -> LEFT ALONE "
          f"(spent history; will not be re-entered)")

    if not to_repair:
        print("\nnothing to repair.")
        return 0

    if not args.apply:
        print("\nDRY RUN -- nothing written. Re-run with --apply.")
        return 0

    for stage in to_repair:
        trackers[stage]["start_step"] = None
        trackers[stage]["steps_in_stage"] = 0

    out = args.out or args.checkpoint.with_suffix(".trackerfix.pt")
    if out.exists():
        print(f"error: {out} already exists; pass --out explicitly", file=sys.stderr)
        return 2
    torch.save(ckpt, out)
    print(f"\nwrote {out}  ({out.stat().st_size / 1e6:.0f} MB)")
    print(f"input {args.checkpoint} is unmodified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
