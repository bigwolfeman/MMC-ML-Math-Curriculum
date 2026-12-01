#!/usr/bin/env python3
"""Copy a partial Stage 1 checkpoint and mark its token-budget tracker complete.

The model, optimizer, scheduler, sampler cursor, and token counters are preserved
exactly. On resume, the trainer's normal recovered-boundary path performs the
actual curriculum transition and switches to the configured post-Stage-1 mix.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
from typing import Any

import torch


STAGE1_ID = "bundle.stage1_joint_prior_v1"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(16 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def promote_state(
    state: dict[str, Any], *, source: str, source_sha256: str, reason: str
) -> dict[str, Any]:
    curriculum = state.get("curriculum_state")
    sampler = state.get("sampler_state")
    token_budget = state.get("token_budget_state")
    trackers = state.get("completion_trackers")
    if not all(isinstance(value, dict) for value in (curriculum, sampler, token_budget, trackers)):
        raise ValueError("checkpoint lacks complete curriculum resume state")
    if str(curriculum.get("current_stage")) != STAGE1_ID:
        raise ValueError(
            f"checkpoint current stage must be {STAGE1_ID!r}, got "
            f"{curriculum.get('current_stage')!r}"
        )
    if str(sampler.get("current_stage")) != STAGE1_ID:
        raise ValueError("sampler and curriculum Stage 1 states disagree")
    tracker = trackers.get(STAGE1_ID)
    if not isinstance(tracker, dict) or tracker.get("mode") != "token_budget":
        raise ValueError("checkpoint has no Stage 1 token-budget completion tracker")
    live_tokens = int(token_budget.get("stage1_nonpad_tokens", -1))
    tracked_tokens = int(tracker.get("nonpad_tokens", -2))
    if live_tokens < 1 or live_tokens != tracked_tokens:
        raise ValueError(
            f"Stage 1 token counters disagree: budget={live_tokens}, tracker={tracked_tokens}"
        )
    if curriculum.get("graduations"):
        raise ValueError("partial Stage 1 checkpoint unexpectedly contains graduations")

    tracker["manually_completed"] = True
    tracker["manual_reason"] = reason
    promotions = state.setdefault("checkpoint_promotions", [])
    promotions.append(
        {
            "kind": "complete_partial_stage1",
            "stage_id": STAGE1_ID,
            "global_step": int(state.get("global_step", -1)),
            "stage1_nonpad_tokens": live_tokens,
            "source": source,
            "source_sha256": source_sha256,
            "reason": reason,
        }
    )
    return state


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--reason",
        default="Stage 1 truncated after audit rejected arbitrary-boundary bridge packing",
    )
    args = parser.parse_args()
    source = args.input.resolve()
    output = args.output.resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if output.exists():
        raise FileExistsError(output)
    source_sha256 = _sha256(source)
    state = torch.load(source, map_location="cpu", weights_only=False)
    if not isinstance(state, dict):
        raise ValueError("checkpoint root must be a dictionary")
    promote_state(
        state,
        source=str(source),
        source_sha256=source_sha256,
        reason=str(args.reason),
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(output.suffix + f".tmp.{os.getpid()}")
    try:
        torch.save(state, temporary)
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
    print(
        f"promoted {source} -> {output} at step={state['global_step']} "
        f"stage1_tokens={state['token_budget_state']['stage1_nonpad_tokens']}"
    )


if __name__ == "__main__":
    main()
