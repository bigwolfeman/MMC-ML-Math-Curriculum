"""Roll a training checkpoint back to an earlier curriculum stage.

WHY THIS SCRIPT EXISTS
----------------------
``--start-stage`` / ``run.resume_from_stage`` DO NOT roll a resume back. On the
resume path the checkpoint wins outright::

    train_olympiad.py:4099   curriculum_state.load_state_dict(resume_extra_state["curriculum_state"])
    train_olympiad.py:4116   redirect fires only when the checkpoint's stage is
                             ABSENT from the runtime schedule

Since the restored stage is in the schedule, the redirect never fires and the
flag is silently discarded -- training resumes exactly where it left off. Worse,
even if the stage were forced backwards, every completion tracker in the window
is already satisfied (``consecutive_perfect == target``), and the graduation
check is a pure state comparison that needs no fresh eval::

    runs/completion.py:262   if self.consecutive_perfect >= self.target: complete

so the run would graduate one stage per step and land straight back where it
started. A real rollback has to reset the trackers too. That is what this does.

WHAT IT CHANGES (and nothing else)
----------------------------------
* ``curriculum_state['current_stage']`` and ``sampler_state['current_stage']``
* ``curriculum_state['graduations']`` -- entries at/after the target are dropped
* ``completion_trackers`` for every scheduled stage at/after the target: the
  PROGRESS fields are zeroed (``consecutive_perfect``, ``steps_in_stage``,
  ``samples_in_stage``, ``nonpad_tokens``, ``recent_losses``,
  ``manually_completed``) and ``start_step`` is returned to its ``None``
  "not yet entered" sentinel; mode/target/policy are left alone.

  ``start_step`` is the load-bearing one. ``steps_in_stage`` is DERIVED
  (``step - start_step``, completion.py:185) and recomputed on the stage's very
  next step, so zeroing it alone accomplishes exactly nothing -- it is a reset
  that looks complete in the diff and is not. See the comment at the write site.
* ``sampler_state['shard_manager']`` -- dropped, so shards regenerate from the
  live generators instead of restoring cursors into a resident set built for
  the stages we are rolling back FROM

Weights, optimizer state and ``global_step`` are untouched: this rewinds the
curriculum, not the model. The LR scheduler is not stored in the checkpoint at
all and is rebuilt from ``global_step`` on resume (train_olympiad.py:3894), so
it needs nothing here.

The input file is never modified -- the result is written to a new path.

USAGE
-----
    ./.venv/bin/python scripts/rollback_curriculum_stage.py \\
        --checkpoint checkpoints/<run>/final_step_5261669.pt \\
        --to-stage 32.8 \\
        --curriculum configs/curriculum/stage1_joint_then_full_warmup_all.yaml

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

# Progress fields to clear. Everything else in a tracker is policy (mode,
# target, timeout_steps, loss_window_size) and must survive the rollback.
_PROGRESS_RESET = {
    "consecutive_perfect": 0,
    "steps_in_stage": 0,
    "samples_in_stage": 0,
    "nonpad_tokens": 0,
    "recent_losses": [],
    "manually_completed": False,
}


def scheduled_stage_ids(curriculum_path: Path) -> list[str]:
    """The runtime schedule, in order, exactly as training composes it.

    ``restrict_to`` is honoured here for the same reason it exists at all: on a
    repair re-run the runtime schedule is a SUBSET, and a rollback that composed
    the unrestricted chain would report resetting 1,142 trackers when the run
    has 433 stages. The extra resets are harmless (those trackers are orphaned
    on resume and dropped), but the report would be describing a different
    schedule than the one about to train, and this script's whole job is to
    make a silent mismatch visible.
    """
    from olympiad_data.training.hydra_runtime import resolve_restrict_to

    config_root = curriculum_path.parent.parent
    curriculum = yaml.safe_load(curriculum_path.read_text())
    restrict_to, restrict_excludes = resolve_restrict_to(
        curriculum, config_root=config_root
    )
    schedule = compose_schedule_fragments(
        curriculum["schedule_fragments"],
        config_root=config_root,
        stage1_id=curriculum["stage1"]["stage_id"],
        prestage_warmup=curriculum.get("prestage_warmup"),
        expand_bundles=bool(curriculum.get("expand_bundles", False)),
        restrict_to=restrict_to,
        restrict_excludes_from_lookback=restrict_excludes,
    )
    return [str(stage["stage_id"]) for stage in schedule]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--to-stage", required=True,
                        help="stage id to resume at, e.g. 32.8")
    parser.add_argument("--curriculum", required=True, type=Path,
                        help="the curriculum yaml the run was launched with")
    parser.add_argument("--out", type=Path,
                        help="output path (default: <checkpoint>.rollback_<stage>.pt)")
    parser.add_argument("--apply", action="store_true",
                        help="actually write the output file")
    args = parser.parse_args()

    order = scheduled_stage_ids(args.curriculum)
    if args.to_stage not in order:
        print(f"error: {args.to_stage!r} is not in the schedule composed from "
              f"{args.curriculum}", file=sys.stderr)
        print(f"       nearest: {[s for s in order if s.startswith(args.to_stage[:4])]}",
              file=sys.stderr)
        return 2
    cut = order.index(args.to_stage)
    from_here = set(order[cut:])

    ckpt = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    curriculum_state = ckpt["curriculum_state"]
    sampler_state = ckpt["sampler_state"]
    trackers = ckpt["completion_trackers"]

    was = str(curriculum_state["current_stage"])
    if order.index(was) < cut if was in order else False:
        print(f"error: checkpoint is at {was}, which is BEFORE {args.to_stage}. "
              f"This script only rewinds.", file=sys.stderr)
        return 2

    # --- what will change ---------------------------------------------------
    dropped = [g for g in curriculum_state["graduations"] if str(g[0]) in from_here]
    reset = [
        stage for stage, tracker in trackers.items()
        if stage in from_here and (
            tracker.get("consecutive_perfect", 0)
            or tracker.get("samples_in_stage", 0)
            or tracker.get("nonpad_tokens", 0)
            or tracker.get("manually_completed", False)
        )
    ]
    resident = tuple((sampler_state.get("shard_manager") or {}).get("stages", ()))

    print(f"checkpoint      {args.checkpoint}")
    print(f"global_step     {ckpt['global_step']:,}  (unchanged -- weights are not touched)")
    print(f"current_stage   {was}  ->  {args.to_stage}")
    print(f"schedule        {len(order)} stages; {len(from_here)} at/after the target")
    print(f"graduations     dropping {len(dropped)}"
          + (f"  (first {dropped[0][0]} @ {dropped[0][1]:,}, last {dropped[-1][0]} @ {dropped[-1][1]:,})"
             if dropped else ""))
    print(f"trackers        resetting progress on {len(reset)}")
    for stage in reset[:12]:
        t = trackers[stage]
        print(f"                  {stage:<12} mode={t.get('mode'):<14} "
              f"consec={t.get('consecutive_perfect')}/{t.get('target')} "
              f"samples={t.get('samples_in_stage')}")
    if len(reset) > 12:
        print(f"                  ... and {len(reset) - 12} more")
    print(f"shard_manager   dropping resident set of {len(resident)} stages "
          f"{resident[:4]}{'...' if len(resident) > 4 else ''}")
    print("                (shards regenerate from the LIVE generators on resume;")
    print("                 they are RAM-only, so there is no disk cache to clear)")

    if not args.apply:
        print("\nDRY RUN -- nothing written. Re-run with --apply.")
        return 0

    # --- apply --------------------------------------------------------------
    curriculum_state["current_stage"] = args.to_stage
    curriculum_state["graduations"] = [
        tuple(g) for g in curriculum_state["graduations"] if str(g[0]) not in from_here
    ]
    metrics = curriculum_state.get("stage_metrics")
    if isinstance(metrics, dict):
        for stage in list(metrics):
            if str(stage) in from_here:
                del metrics[stage]

    sampler_state["current_stage"] = args.to_stage
    sampler_state.pop("shard_manager", None)

    step = int(ckpt["global_step"])
    for stage in from_here:
        tracker = trackers.get(stage)
        if tracker is None:
            continue
        tracker.update(_PROGRESS_RESET)
        tracker["current_step"] = step
        # None is the "not yet entered" sentinel; record_step() stamps it on the
        # stage's first step (completion.py:181). Setting it to `step` here
        # instead is what made the 2026-07-26 run die: `steps_in_stage` is
        # DERIVED (`step - start_step`, completion.py:185), so zeroing it in
        # _PROGRESS_RESET above is a no-op that merely looks like a reset. Every
        # not-yet-reached stage then believed it had started at the rollback
        # step, and its timeout fired the instant the run entered it --
        # 140,733 "steps in stage" one step after graduating into bundle.35.
        tracker["start_step"] = None

    out = args.out or args.checkpoint.with_suffix(
        f".rollback_{args.to_stage.replace('.', '_')}.pt"
    )
    if out.exists():
        print(f"error: {out} already exists; pass --out explicitly", file=sys.stderr)
        return 2
    torch.save(ckpt, out)
    print(f"\nwrote {out}  ({out.stat().st_size / 1e6:.0f} MB)")
    print(f"input {args.checkpoint} is unmodified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
