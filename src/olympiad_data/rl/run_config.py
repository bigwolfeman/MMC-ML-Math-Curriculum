"""Behavior-safe run configuration layer for RL rollout batches."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Mapping, TypeAlias

import yaml

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.rl.selection import RLExperimentSelection, load_rl_selection


ScalarValue: TypeAlias = str | int | float | bool | None

_TOP_LEVEL_KEYS = frozenset(
    {
        "schema_version",
        "name",
        "run_id",
        "selection",
        "counts",
        "output_root",
        "seed",
        "timestamp_ms",
        "telemetry",
        "curriculum",
        "loss",
        "record_format",
    }
)
_SELECTION_KEYS = frozenset({"ref"})
_COUNTS_KEYS = frozenset({"sample", "eval"})
_DECLARATIVE_KNOB_SECTIONS = frozenset({"telemetry", "curriculum", "loss"})
_BEHAVIOR_KEYS = frozenset(
    {
        "callback",
        "callbacks",
        "callable",
        "class",
        "command",
        "commands",
        "entrypoint",
        "eval",
        "exec",
        "factory",
        "function",
        "gate",
        "gates",
        "hook",
        "hooks",
        "import",
        "imports",
        "lambda",
        "module",
        "parser",
        "parsers",
        "phase",
        "phases",
        "plugin",
        "plugins",
        "policies",
        "policy",
        "predicate",
        "predicates",
        "python",
        "python_path",
        "reducer",
        "reducers",
        "script",
        "scripts",
        "shell",
        "sink",
        "sinks",
    }
)


@dataclass(frozen=True, slots=True)
class RLScalarKnob:
    key: str
    value: ScalarValue


@dataclass(frozen=True, slots=True)
class RLRunCounts:
    sample: int
    eval: int


@dataclass(frozen=True, slots=True)
class RLRunConfig:
    schema_version: Literal[1]
    name: str
    selection_ref: str
    counts: RLRunCounts
    output_root: Path
    run_id: str | None = None
    seed: int | None = None
    timestamp_ms: int | None = None
    telemetry: tuple[RLScalarKnob, ...] = ()
    curriculum: tuple[RLScalarKnob, ...] = ()
    loss: tuple[RLScalarKnob, ...] = ()
    # The policy's record format (core/record_format.py): which answer
    # wrapper the strict ``record_answer_v1`` parser reads. None = the
    # default config (``\\boxed{}``).
    record_format: RecordFormatConfig | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "RLRunConfig":
        _require_mapping(data, "rl run config")
        _reject_behavior_keys_recursive(data, "rl run config")
        _require_allowed_keys(data, _TOP_LEVEL_KEYS, "rl run config")
        _require_present(data, {"schema_version", "name", "selection", "counts", "output_root"}, "rl run config")

        if data["schema_version"] != 1:
            raise ValueError("rl run config schema_version must be 1")

        name = _require_nonempty_str(data["name"], "name")
        run_id = _optional_str(data.get("run_id"), "run_id")
        if run_id is not None:
            _validate_path_component(run_id, "run_id")

        return cls(
            schema_version=1,
            name=name,
            run_id=run_id,
            selection_ref=_selection_ref(data["selection"]),
            counts=_counts(data["counts"]),
            output_root=Path(_require_nonempty_str(data["output_root"], "output_root")),
            seed=_optional_int(data.get("seed"), "seed"),
            timestamp_ms=_optional_int(data.get("timestamp_ms"), "timestamp_ms"),
            telemetry=_scalar_knobs(data.get("telemetry", {}), "telemetry"),
            curriculum=_scalar_knobs(data.get("curriculum", {}), "curriculum"),
            loss=_scalar_knobs(data.get("loss", {}), "loss"),
            record_format=_record_format(data.get("record_format")),
        )


def _record_format(value: Any) -> RecordFormatConfig | None:
    if value is None:
        return None
    _require_mapping(value, "record_format")
    return RecordFormatConfig.from_mapping(value)


@dataclass(frozen=True, slots=True)
class RLRunBundle:
    config: RLRunConfig
    selection: RLExperimentSelection
    output_dir: Path

    @property
    def run_id(self) -> str | None:
        return self.config.run_id

    @property
    def sample_count(self) -> int:
        return self.config.counts.sample

    @property
    def eval_count(self) -> int:
        return self.config.counts.eval


def resolve_rl_run_config_path(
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
    raise FileNotFoundError(f"RL run config not found: {name_or_path}\n  Tried:\n    - {tried}")


def load_rl_run_config(
    config: str | Path | Mapping[str, Any],
    *,
    search_paths: tuple[str | Path, ...] | list[str | Path] | None = None,
    selection_search_paths: tuple[str | Path, ...] | list[str | Path] | None = None,
) -> RLRunBundle:
    """Load an RL run config and resolve its referenced experiment selection."""

    run_config = _load_config(config, search_paths=search_paths)
    selection = load_rl_selection(run_config.selection_ref, search_paths=selection_search_paths)
    return RLRunBundle(
        config=run_config,
        selection=selection,
        output_dir=build_run_output_dir(run_config),
    )


def build_run_output_dir(
    config_or_bundle: RLRunConfig | RLRunBundle | str | Path,
    *,
    run_name: str | None = None,
    run_id: str | None = None,
) -> Path:
    """Build the deterministic artifact directory for a run config."""

    if isinstance(config_or_bundle, RLRunBundle):
        config = config_or_bundle.config
        root = config.output_root
        component = config.run_id or config.name
    elif isinstance(config_or_bundle, RLRunConfig):
        root = config_or_bundle.output_root
        component = config_or_bundle.run_id or config_or_bundle.name
    else:
        root = Path(config_or_bundle)
        component = run_id or run_name
        if component is None:
            raise ValueError("run_name or run_id is required when building from an output root")

    _validate_path_component(component, "run output directory component")
    return Path(root) / component


def _load_config(
    config: str | Path | Mapping[str, Any],
    *,
    search_paths: tuple[str | Path, ...] | list[str | Path] | None,
) -> RLRunConfig:
    if isinstance(config, Mapping):
        return RLRunConfig.from_dict(config)

    path = resolve_rl_run_config_path(config, search_paths=search_paths)
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if data is None:
        raise ValueError(f"RL run config {path} is empty")
    if not isinstance(data, Mapping):
        raise ValueError(f"RL run config {path} must contain a mapping")
    return RLRunConfig.from_dict(data)


def _selection_ref(value: object) -> str:
    if isinstance(value, str):
        return _require_nonempty_str(value, "selection")
    _require_mapping(value, "selection")
    _require_allowed_keys(value, _SELECTION_KEYS, "selection")
    _require_present(value, _SELECTION_KEYS, "selection")
    return _require_nonempty_str(value["ref"], "selection.ref")


def _counts(value: object) -> RLRunCounts:
    _require_mapping(value, "counts")
    _require_allowed_keys(value, _COUNTS_KEYS, "counts")
    _require_present(value, _COUNTS_KEYS, "counts")
    return RLRunCounts(
        sample=_positive_int(value["sample"], "counts.sample"),
        eval=_positive_int(value["eval"], "counts.eval"),
    )


def _scalar_knobs(value: object, section: str) -> tuple[RLScalarKnob, ...]:
    _require_mapping(value, section)
    knobs: list[RLScalarKnob] = []
    for key, scalar in value.items():
        key_str = _require_nonempty_str(key, f"{section} key")
        if key_str.lower() in _BEHAVIOR_KEYS:
            raise ValueError(f"{section}.{key_str} is an executable/behavior key")
        if not _is_scalar(scalar):
            raise ValueError(f"{section}.{key_str} must be a scalar value")
        knobs.append(RLScalarKnob(key=key_str, value=scalar))
    return tuple(sorted(knobs, key=lambda knob: knob.key))


def _reject_behavior_keys_recursive(value: object, path: str) -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            key_str = str(key)
            child_path = f"{path}.{key_str}"
            if key_str.lower() in _BEHAVIOR_KEYS and not _is_schema_exception(path, key_str):
                raise ValueError(f"{child_path} is an executable/behavior key")
            _reject_behavior_keys_recursive(child, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_behavior_keys_recursive(child, f"{path}[{index}]")


def _require_allowed_keys(data: Mapping[str, Any], allowed: frozenset[str], section: str) -> None:
    unknown = sorted(str(key) for key in data if str(key) not in allowed)
    if unknown:
        raise ValueError(f"{section} contains unknown keys: {unknown}")


def _require_present(data: Mapping[str, Any], required: frozenset[str] | set[str], section: str) -> None:
    missing = sorted(required.difference(str(key) for key in data))
    if missing:
        raise ValueError(f"{section} is missing required keys: {missing}")


def _require_mapping(value: object, section: str) -> None:
    if not isinstance(value, Mapping):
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
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field} must be an integer")
    return value


def _positive_int(value: object, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field} must be an integer")
    if value < 1:
        raise ValueError(f"{field} must be >= 1")
    return value


def _is_scalar(value: object) -> bool:
    return value is None or isinstance(value, (str, int, float, bool))


def _is_schema_exception(path: str, key: str) -> bool:
    return path == "rl run config.counts" and key in _COUNTS_KEYS


def _validate_path_component(value: str, field: str) -> None:
    part = Path(value)
    if part.name != value or value in {".", ".."}:
        raise ValueError(f"{field} must be a single path component")
