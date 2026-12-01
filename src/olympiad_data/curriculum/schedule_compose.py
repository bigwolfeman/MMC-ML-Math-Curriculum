"""Compose validated run fragments into one Stage 1 -> Stage 70 schedule."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Mapping, Optional, Sequence

import yaml

from olympiad_data.generators.registry import GeneratorRegistry


# Standard per-substage graduation policy (matches the historical registry_parents
# expansion): graduate a substage after 6 consecutive perfect AIME evals, with a
# 100k-step safety timeout.
_PERSUB_COMPLETION: dict[str, Any] = {
    "mode": "aime_accuracy",
    "consecutive_perfect_evals": 6,
    "timeout_steps": 100000,
}


def _parent(stage: str) -> int:
    head = str(stage).split(".", 1)[0]
    if not head.isdigit():
        raise ValueError(f"real sample stage must start with numeric parent: {stage!r}")
    return int(head)


def _warmup_stage_dict(
    warmup_id: str, members: Sequence[str], target_samples: int
) -> dict[str, Any]:
    """A fixed-exposure warmup preview over ``members`` (samples completion).

    Shows all of a parent stage's substages mixed for a batch-invariant sample
    budget, before the per-substage curriculum drills each one. The warmup does
    NOT own its members (they are graduated per-substage right after), so it is
    never registered in the composer's duplicate guard.
    """
    members = list(members)
    return {
        "stage_id": warmup_id,
        "description": (
            f"Fixed {int(target_samples)}-sample warmup preview of "
            f"{len(members)} substage(s) before per-substage graduation"
        ),
        "sample_stages": members,
        "eval_stages": members,
        "completion": {"mode": "samples", "target_samples": int(target_samples)},
    }


def _persub_stage_dict(member: str, *, exclude_from_lookback: bool = False) -> dict[str, Any]:
    """A single substage graduated on the standard per-substage policy."""
    stage: dict[str, Any] = {
        "stage_id": member,
        "description": f"Certified Olympiad curriculum stage {member}",
        "completion": dict(_PERSUB_COMPLETION),
    }
    if exclude_from_lookback:
        stage["exclude_from_lookback"] = True
    return stage


class RestrictionError(ValueError):
    """A ``restrict_to`` list that does not describe the schedule it filters."""


def _restriction(restrict_to: Optional[Sequence[str]]) -> Optional[set[str]]:
    if restrict_to is None:
        return None
    wanted = {str(value) for value in restrict_to}
    if not wanted:
        raise RestrictionError(
            "restrict_to is an empty list. An empty restriction composes an "
            "empty schedule, which trains nothing and reports no error -- pass "
            "None to mean 'no restriction' instead."
        )
    return wanted


def compose_schedule_fragments(
    fragments: Sequence[Mapping[str, Any]],
    *,
    config_root: Path,
    stage1_id: Optional[str],
    prestage_warmup: Optional[Mapping[str, Any]] = None,
    expand_bundles: bool = False,
    restrict_to: Optional[Sequence[str]] = None,
    restrict_excludes_from_lookback: bool = True,
) -> list[dict[str, Any]]:
    """Load, filter, and concatenate fragment stages with duplicate rejection.

    Two independent transforms convert a bundled schedule into a per-substage one:

    - ``expand_bundles``: emit each bundle path fragment as its substages
      graduated individually (no mixed graduation), instead of keeping the
      bundle as a single mixed stage. Registry-parent fragments are already
      per-substage, so this only affects bundle fragments.
    - ``prestage_warmup``: prepend a fixed-sample warmup preview before every
      parent group (registry parents AND bundles), then graduate its substages
      individually. Implies expansion (a warmup only makes sense if the substages
      are then drilled), so it forces bundle expansion on regardless of
      ``expand_bundles``.

    So: neither -> historical bundled behavior; ``expand_bundles`` alone -> pure
    per-substage, no mixes (the control baseline); ``prestage_warmup`` -> short
    warmup mix then per-substage (the treatment). All uniform, no per-stage
    hand-authoring.

    Args:
        stage1_id: the Stage 1 joint-prior bundle prepended to the schedule,
            whose members are every real stage the fragments schedule. None
            composes the fragment stages alone (a phased SmolLM2 schedule has
            no Stage 1; curriculum/phase_compose.py).
        prestage_warmup: ``{"enabled": bool, "target_samples": int}``. When
            enabled, ``target_samples`` (default 96_000 = 2_000 steps at batch
            48) is the fixed data exposure for each injected warmup.
        expand_bundles: expand bundle fragments to per-substage stages without a
            warmup. Ignored (treated as True) when ``prestage_warmup`` is enabled.
        restrict_to: keep ONLY these substages, dropping every other member of
            every fragment. This is the repair-re-run transform: after a
            generator repair, the model must step through the stages whose data
            actually moved and review the rest, so the schedule shrinks to the
            changed set while the fragment chain keeps owning the ORDER. The
            filter runs before the duplicate guard, so stage 1's member list
            (built from ``seen_real``) follows the restriction too.

            Every id must be reachable, and the result must be non-empty --
            both raise. A restriction that silently matches nothing composes an
            empty schedule, and an empty schedule trains happily and forever.
        restrict_excludes_from_lookback: with ``restrict_to``, stamp
            ``exclude_from_lookback`` on every surviving stage. Default True and
            that is the point: a stage being RETRAINED must not also be fed by
            the review bucket, and deriving the exclusion from the schedule
            rather than from a second hand-written list is what stops the two
            drifting apart. `RunConfig.get_lookback_exclusions` unions these
            per-stage flags with the global list.
    """
    warmup_enabled = bool(prestage_warmup and prestage_warmup.get("enabled"))
    warmup_target_samples = (
        int(prestage_warmup.get("target_samples", 96_000)) if warmup_enabled else 0
    )
    if warmup_enabled and warmup_target_samples < 1:
        raise ValueError(
            f"prestage_warmup.target_samples must be >= 1, got {warmup_target_samples}"
        )
    # A warmup is always followed by per-substage graduation, so it implies
    # expansion of bundle fragments.
    expand_bundles = bool(expand_bundles) or warmup_enabled

    wanted = _restriction(restrict_to)
    exclude_lookback = bool(wanted is not None and restrict_excludes_from_lookback)
    matched: set[str] = set()

    composed: list[dict[str, Any]] = []
    seen_real: dict[str, str] = {}
    from olympiad_data.curriculum.stages import SIBLING_STAGE_IDS, _get_deprecated_stages
    deprecated = {str(value) for value in _get_deprecated_stages()}
    for fragment in fragments:
        if "registry_parents" in fragment:
            from olympiad_data.vocab.runtime_resolver import enumerate_runtime_stage_ids

            label = f"registry_parents={list(fragment['registry_parents'])}"
            for parent in fragment["registry_parents"]:
                # A registry expansion owns the parent's own lanes only. Sibling
                # stages are registered under the same parent but are scheduled
                # by their bundle fragment; emitting them here would insert them
                # mid-schedule (shifting every later stage index) and would
                # collide with that fragment the day it is wired.
                parent_members = [
                    str(member_value)
                    for member_value in enumerate_runtime_stage_ids([int(parent)])
                    if str(member_value) not in SIBLING_STAGE_IDS
                ]
                if wanted is not None:
                    matched.update(value for value in parent_members if value in wanted)
                    parent_members = [v for v in parent_members if v in wanted]
                    if not parent_members:
                        continue
                for member in parent_members:
                    if member in seen_real:
                        raise ValueError(
                            f"sample stage {member} appears in both {seen_real[member]} and {label}"
                        )
                    if not GeneratorRegistry.for_stage(member, instantiate=False):
                        raise ValueError(f"sample stage {member} has no registered generator")
                    seen_real[member] = label
                if warmup_enabled and parent_members:
                    composed.append(
                        _warmup_stage_dict(
                            f"bundle.{int(parent)}.warmup",
                            parent_members,
                            warmup_target_samples,
                        )
                    )
                for member in parent_members:
                    composed.append(
                        _persub_stage_dict(member, exclude_from_lookback=exclude_lookback)
                    )
            continue
        relative_path = str(fragment["path"])
        path = (config_root / relative_path).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"schedule fragment not found: {path}")
        document = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        stages = document.get("stages")
        if not isinstance(stages, list):
            raise ValueError(f"schedule fragment {path} has no stages list")
        parents = fragment.get("include_parents")
        included_parents = {int(value) for value in parents} if parents is not None else None

        for raw_stage in stages:
            stage = deepcopy(raw_stage)
            stage_id = str(stage["stage_id"])
            stage.setdefault(
                "description", f"Certified Olympiad curriculum bundle {stage_id}"
            )
            # A warmup/preview bundle intentionally re-covers members that are (or
            # will be) graduated per-substage elsewhere in the schedule. Such a
            # stage opts out of duplicate-rejection: its members are validated to
            # exist but NOT registered in seen_real, so the later per-substage
            # stages are not rejected as duplicates. Popped so it never reaches
            # StageSpec construction.
            reuse_members = bool(stage.pop("reuse_members", False))
            members = [str(value) for value in stage.get("sample_stages", [stage_id])]
            members = [value for value in members if value not in deprecated]
            if included_parents is not None:
                members = [value for value in members if _parent(value) in included_parents]
            if wanted is not None:
                matched.update(value for value in members if value in wanted)
                members = [value for value in members if value in wanted]
            if not members:
                continue
            for member in members:
                registered = GeneratorRegistry.for_stage(member, instantiate=False)
                if not registered:
                    raise ValueError(f"sample stage {member} has no registered generator")
                if reuse_members:
                    continue
                if member in seen_real:
                    raise ValueError(
                        f"sample stage {member} appears in both {seen_real[member]} and {relative_path}"
                    )
                seen_real[member] = relative_path
            # Global prestage-warmup transform: convert this bundle into a fixed
            # sample warmup preview followed by per-substage graduation. An
            # explicit reuse_members bundle is already a warmup, so it is left
            # untouched (no double warmup).
            if warmup_enabled and not reuse_members:
                composed.append(
                    _warmup_stage_dict(
                        f"{stage_id}.warmup", members, warmup_target_samples
                    )
                )
                for member in members:
                    composed.append(
                        _persub_stage_dict(member, exclude_from_lookback=exclude_lookback)
                    )
                continue
            # Expansion without warmup: emit the bundle's members as individual
            # per-substage stages (no mixed graduation), the pure per-substage
            # control baseline.
            if expand_bundles and not reuse_members:
                for member in members:
                    composed.append(
                        _persub_stage_dict(member, exclude_from_lookback=exclude_lookback)
                    )
                continue
            if "sample_stages" in stage or len(members) > 1:
                stage["sample_stages"] = members
                eval_members = [str(value) for value in stage.get("eval_stages", members)]
                stage["eval_stages"] = [value for value in eval_members if value in set(members)]
                if not stage["eval_stages"]:
                    raise ValueError(f"stage {stage_id} has no eval members after filtering")
            else:
                stage["stage_id"] = members[0]
            composed.append(stage)

    if wanted is not None:
        # A restriction naming stages the fragment chain never emits is the
        # dangerous failure: the schedule composes, training starts, and it
        # quietly covers less than asked. Two ways it happens -- a typo, and a
        # stage that is real but sits behind `retired_parent_stages` or the
        # deprecated filter -- and neither raises anywhere else.
        missing = sorted(wanted - matched)
        if missing:
            raise RestrictionError(
                f"restrict_to names {len(missing)} stage(s) the fragment chain "
                f"never emits, so the composed schedule silently covers less "
                f"than asked: {missing[:20]}"
                + (f" ... (+{len(missing) - 20} more)" if len(missing) > 20 else "")
                + ". They are absent from every fragment, deprecated, or under a "
                "retired parent."
            )
        if not seen_real:
            raise RestrictionError(
                "restrict_to matched no stages at all; the composed schedule "
                "would be stage 1 alone"
            )

    if stage1_id is None:
        return composed
    all_members = list(seen_real)
    stage1 = {
        "stage_id": stage1_id,
        "description": "Hierarchical all-stage formal preview plus named alignment/language mixture",
        "sample_stages": all_members,
        "eval_stages": all_members,
        "completion": {"mode": "token_budget", "target_nonpad_tokens": 150_000_000},
    }
    return [stage1, *composed]


def real_sample_stages(schedule: Sequence[Mapping[str, Any]]) -> tuple[str, ...]:
    output: list[str] = []
    for stage in schedule:
        stage_id = str(stage["stage_id"])
        if stage_id.startswith("bundle.stage1"):
            continue
        # Warmup previews re-cover members owned by their per-substage stages;
        # skip them so real sample stages are not double-counted.
        if stage_id.endswith(".warmup"):
            continue
        output.extend(str(value) for value in stage.get("sample_stages", [stage_id]))
    return tuple(output)
