"""YAML selection surface for RL experiments.

The selection schema intentionally names registered Python behavior. It does
not define rollout phases, gates, parsers, imports, commands, or loss code.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Mapping

import yaml

import olympiad_data.rl.standard_rollouts  # noqa: F401 - registers standard RL objects
from olympiad_data.rl.dsl.registry import (
    loss_registry,
    rollout_registry,
    telemetry_profile_registry,
)
from olympiad_data.rl.prompt_adapters import distractor_policy_ids, prompt_adapter_ids
from olympiad_data.runs.schema import validate_stage_id


_TOP_LEVEL_KEYS = frozenset({"schema_version", "name", "rollout", "loss", "telemetry", "source"})
_REF_KEYS = frozenset({"id"})
_SOURCE_KEYS = frozenset(
    {
        "kind",
        "sample_stages",
        "eval_stages",
        "generator_name",
        "problem_type",
        "difficulty",
        "seed",
        "require_certification",
        "certification_policy",
        "required_level",
        "use_z3",
        "max_retries",
        "sample_tasks",
        "eval_tasks",
        "prompt_adapter",
        "distractor_policy",
    }
)
_FIXED_TASK_KEYS = frozenset({"problem", "answer", "stage_id", "problem_type", "seed"})
_BEHAVIOR_KEYS = frozenset(
    {
        "params",
        "phases",
        "policies",
        "policy",
        "gates",
        "gate",
        "parser",
        "parsers",
        "predicate",
        "predicates",
        "credit",
        "python",
        "python_path",
        "module",
        "import",
        "callback",
        "command",
        "shell",
        "sink",
        "sinks",
        "reducers",
        "allow_hidden",
        "allow_hidden_task",
        "artifact_visibility",
        "export_artifacts",
        "prompt_template",
        "security",
    }
)


@dataclass(frozen=True, slots=True)
class SelectionRef:
    id: str


@dataclass(frozen=True, slots=True)
class FixedRolloutTaskSelection:
    problem: str
    answer: str
    stage_id: str | None = None
    problem_type: str | None = None
    seed: int | None = None


@dataclass(frozen=True, slots=True)
class SourceSelection:
    kind: Literal["stage_bundle", "fixed_tasks"]
    sample_stages: tuple[str, ...] = ()
    eval_stages: tuple[str, ...] = ()
    generator_name: str | None = None
    problem_type: str | None = None
    difficulty: float = 1.0
    seed: int | None = None
    require_certification: bool = True
    certification_policy: str | None = "olympiad_certified"
    required_level: str | None = None
    use_z3: bool = True
    max_retries: int = 25
    prompt_adapter: str = "none"
    distractor_policy: str = "none"
    sample_tasks: tuple[FixedRolloutTaskSelection, ...] = ()
    eval_tasks: tuple[FixedRolloutTaskSelection, ...] = ()


@dataclass(frozen=True, slots=True)
class RLExperimentSelection:
    schema_version: Literal[1]
    name: str
    rollout: SelectionRef
    loss: SelectionRef
    telemetry: SelectionRef
    source: SourceSelection

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "RLExperimentSelection":
        _require_mapping(data, "rl selection")
        _reject_behavior_keys(data, "rl selection")
        _require_exact_keys(data, _TOP_LEVEL_KEYS, "rl selection")

        if data["schema_version"] != 1:
            raise ValueError("rl selection schema_version must be 1")
        name = _require_nonempty_str(data["name"], "name")
        rollout = _selection_ref(data["rollout"], "rollout")
        loss = _selection_ref(data["loss"], "loss")
        telemetry = _selection_ref(data["telemetry"], "telemetry")
        source = _source_selection(data["source"])

        _require_registered(rollout_registry.keys(), rollout.id, "rollout")
        _require_registered(loss_registry.keys(), loss.id, "loss")
        _require_registered(telemetry_profile_registry.keys(), telemetry.id, "telemetry")

        return cls(
            schema_version=1,
            name=name,
            rollout=rollout,
            loss=loss,
            telemetry=telemetry,
            source=source,
        )


def resolve_rl_config_path(
    name_or_path: str | Path,
    *,
    search_paths: tuple[str | Path, ...] | list[str | Path] | None = None,
) -> Path:
    name = Path(name_or_path)
    candidates = [name]
    if name.suffix not in {".yaml", ".yml"}:
        candidates.append(Path(f"{name_or_path}.yaml"))
    candidates.append(Path("configs/rl") / f"{name.stem}.yaml")
    if search_paths:
        for search_path in search_paths:
            root = Path(search_path)
            candidates.append(root / name)
            if name.suffix not in {".yaml", ".yml"}:
                candidates.append(root / f"{name.stem}.yaml")

    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return candidate.resolve()

    tried = "\n    - ".join(str(candidate) for candidate in candidates)
    raise FileNotFoundError(f"RL config not found: {name_or_path}\n  Tried:\n    - {tried}")


def load_rl_selection(
    name_or_path: str | Path,
    *,
    search_paths: tuple[str | Path, ...] | list[str | Path] | None = None,
) -> RLExperimentSelection:
    path = resolve_rl_config_path(name_or_path, search_paths=search_paths)
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if data is None:
        raise ValueError(f"RL config {path} is empty")
    if not isinstance(data, Mapping):
        raise ValueError(f"RL config {path} must contain a mapping")
    return RLExperimentSelection.from_dict(data)


def _selection_ref(data: object, section: str) -> SelectionRef:
    _require_mapping(data, section)
    _reject_behavior_keys(data, section)
    _require_exact_keys(data, _REF_KEYS, section)
    return SelectionRef(id=_require_nonempty_str(data["id"], f"{section}.id"))


def _source_selection(data: object) -> SourceSelection:
    _require_mapping(data, "source")
    _reject_behavior_keys(data, "source")
    _require_allowed_keys(data, _SOURCE_KEYS, "source")
    kind = _require_nonempty_str(data.get("kind"), "source.kind")
    if kind not in {"stage_bundle", "fixed_tasks"}:
        raise ValueError("source.kind must be 'stage_bundle' or 'fixed_tasks'")

    difficulty = float(data.get("difficulty", 1.0))
    if not 0.0 <= difficulty <= 1.0:
        raise ValueError("source.difficulty must be in [0.0, 1.0]")
    max_retries = int(data.get("max_retries", 25))
    if max_retries < 1:
        raise ValueError("source.max_retries must be >= 1")
    prompt_adapter = _optional_str(data.get("prompt_adapter", "none"), "source.prompt_adapter") or "none"
    distractor_policy = _optional_str(data.get("distractor_policy", "none"), "source.distractor_policy") or "none"
    _require_known_id(prompt_adapter, prompt_adapter_ids(), "source.prompt_adapter")
    _require_known_id(distractor_policy, distractor_policy_ids(), "source.distractor_policy")

    if kind == "stage_bundle":
        sample_stages = _stage_tuple(data.get("sample_stages"), "source.sample_stages")
        eval_stages = _stage_tuple(data.get("eval_stages"), "source.eval_stages")
        sample_tasks: tuple[FixedRolloutTaskSelection, ...] = ()
        eval_tasks: tuple[FixedRolloutTaskSelection, ...] = ()
    else:
        if bool(data.get("require_certification", False)):
            raise ValueError("source.kind='fixed_tasks' does not support require_certification=true")
        sample_stages = ()
        eval_stages = ()
        sample_tasks = _fixed_task_tuple(data.get("sample_tasks"), "source.sample_tasks")
        eval_tasks = _fixed_task_tuple(data.get("eval_tasks"), "source.eval_tasks")

    return SourceSelection(
        kind=kind,
        sample_stages=sample_stages,
        eval_stages=eval_stages,
        generator_name=_optional_str(data.get("generator_name"), "source.generator_name"),
        problem_type=_optional_str(data.get("problem_type"), "source.problem_type"),
        difficulty=difficulty,
        seed=_optional_int(data.get("seed"), "source.seed"),
        require_certification=bool(data.get("require_certification", True)),
        certification_policy=_optional_str(
            data.get("certification_policy", "olympiad_certified"),
            "source.certification_policy",
        ),
        required_level=_optional_str(data.get("required_level"), "source.required_level"),
        use_z3=bool(data.get("use_z3", True)),
        max_retries=max_retries,
        prompt_adapter=prompt_adapter,
        distractor_policy=distractor_policy,
        sample_tasks=sample_tasks,
        eval_tasks=eval_tasks,
    )


def _stage_tuple(value: object, field: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field} must be a non-empty list")
    stages = tuple(_require_nonempty_str(item, field) for item in value)
    for stage in stages:
        validate_stage_id(stage)
    return stages


def _fixed_task_tuple(value: object, field: str) -> tuple[FixedRolloutTaskSelection, ...]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field} must be a non-empty list")
    return tuple(_fixed_task(item, f"{field}[{index}]") for index, item in enumerate(value))


def _fixed_task(value: object, field: str) -> FixedRolloutTaskSelection:
    _require_mapping(value, field)
    _reject_behavior_keys(value, field)
    _require_allowed_keys(value, _FIXED_TASK_KEYS, field)
    missing = sorted({"problem", "answer"}.difference(str(key) for key in value))
    if missing:
        raise ValueError(f"{field} is missing required keys: {missing}")
    return FixedRolloutTaskSelection(
        problem=_require_nonempty_str(value["problem"], f"{field}.problem"),
        answer=_require_nonempty_str(value["answer"], f"{field}.answer"),
        stage_id=_optional_str(value.get("stage_id"), f"{field}.stage_id"),
        problem_type=_optional_str(value.get("problem_type"), f"{field}.problem_type"),
        seed=_optional_int(value.get("seed"), f"{field}.seed"),
    )


def _require_registered(registered: frozenset[str], key: str, kind: str) -> None:
    if key not in registered:
        available = ", ".join(sorted(registered)) or "(none)"
        raise ValueError(f"unknown {kind} id {key!r}; available: {available}")


def _reject_behavior_keys(data: object, section: str) -> None:
    if not isinstance(data, Mapping):
        return
    illegal = sorted(str(key) for key in data if str(key) in _BEHAVIOR_KEYS)
    if illegal:
        raise ValueError(f"{section} contains behavior keys not allowed in YAML: {illegal}")


def _require_exact_keys(data: Mapping[str, Any], allowed: frozenset[str], section: str) -> None:
    _require_allowed_keys(data, allowed, section)
    missing = sorted(allowed.difference(str(key) for key in data))
    if missing:
        raise ValueError(f"{section} is missing required keys: {missing}")


def _require_allowed_keys(data: Mapping[str, Any], allowed: frozenset[str], section: str) -> None:
    unknown = sorted(str(key) for key in data if str(key) not in allowed)
    if unknown:
        raise ValueError(f"{section} contains unknown keys: {unknown}")


def _require_known_id(value: str, allowed: frozenset[str], field: str) -> None:
    if value not in allowed:
        available = ", ".join(sorted(allowed))
        raise ValueError(f"{field} must be one of: {available}")


def _require_mapping(data: object, section: str) -> None:
    if not isinstance(data, Mapping):
        raise ValueError(f"{section} must be a mapping")


def _require_nonempty_str(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def _optional_str(value: object, field: str) -> str | None:
    if value is None:
        return None
    return _require_nonempty_str(value, field)


def _optional_int(value: object, field: str) -> int | None:
    if value is None:
        return None
    if not isinstance(value, int):
        raise ValueError(f"{field} must be an integer")
    return value
