"""Deterministic leakage checks for RL rollout artifacts."""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, fields, is_dataclass
try:
    from enum import StrEnum
except ImportError:
    from strenum import StrEnum  # type: ignore[no-redef]
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from olympiad_data.rl.schema import Artifact, Visibility

_NON_ALNUM_RE = re.compile(r"[^0-9a-z]+")
_HASH_KEY_SUFFIXES = ("sha256",)


def is_high_risk_sensitive_value(value: str) -> bool:
    stripped = str(value).strip()
    if not stripped:
        return False
    if len(stripped) >= 4:
        return True
    return any(char.isalpha() for char in stripped)


def sensitive_values_from_artifacts(
    artifacts: Iterable[Artifact],
    *,
    visibilities: frozenset[Visibility] = frozenset({Visibility.HIDDEN, Visibility.TRAIN_ONLY}),
) -> tuple[str, ...]:
    return tuple(
        sorted(
            {
                str(artifact.value)
                for artifact in artifacts
                if artifact.visibility in visibilities
                and is_high_risk_sensitive_value(str(artifact.value))
            }
        )
    )


def public_question_contains_answer_echo(question: str, answer: str) -> bool:
    answer_text = str(answer).strip()
    if not is_high_risk_sensitive_value(answer_text):
        return False
    if answer_text in question:
        return True
    answer_folded = answer_text.casefold()
    question_folded = question.casefold()
    if answer_folded in question_folded:
        return True
    compact_answer = compact_for_leak_scan(answer_text)
    compact_question = compact_for_leak_scan(question)
    return len(compact_answer) >= 4 and compact_answer in compact_question


def assert_no_sensitive_values(
    payload: object,
    sensitive_values: Sequence[str],
    *,
    surface: str,
) -> None:
    hits = find_sensitive_value_hits(payload, sensitive_values)
    if hits:
        examples = ", ".join(f"{hit.value!r} at {hit.path}" for hit in hits[:3])
        raise RuntimeError(f"{surface} attempted to export hidden artifact values: {examples}")


def find_sensitive_value_hits(payload: object, sensitive_values: Sequence[str]) -> tuple["SensitiveValueHit", ...]:
    needles = tuple(
        _SensitiveNeedle.from_value(value)
        for value in sorted({str(value) for value in sensitive_values if is_high_risk_sensitive_value(str(value))})
    )
    if not needles:
        return ()
    hits: list[SensitiveValueHit] = []
    _scan_jsonable(to_jsonable(payload), needles, path="$", hits=hits)
    return tuple(hits)


def to_jsonable(value: Any) -> Any:
    if isinstance(value, StrEnum):
        return value.value
    if is_dataclass(value) and not isinstance(value, type):
        return {field.name: to_jsonable(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, Mapping):
        return {str(key): to_jsonable(inner) for key, inner in value.items()}
    if isinstance(value, (list, tuple, frozenset)):
        return [to_jsonable(inner) for inner in value]
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def stable_json_dumps(value: object) -> str:
    return json.dumps(to_jsonable(value), sort_keys=True)


def compact_for_leak_scan(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", str(value)).casefold()
    return _NON_ALNUM_RE.sub("", normalized)


@dataclass(frozen=True, slots=True)
class SensitiveValueHit:
    value: str
    path: str


@dataclass(frozen=True, slots=True)
class _SensitiveNeedle:
    raw: str
    folded: str
    compact: str

    @classmethod
    def from_value(cls, value: str) -> "_SensitiveNeedle":
        raw = str(value)
        return cls(raw, raw.casefold(), compact_for_leak_scan(raw))


def _scan_jsonable(
    value: object,
    needles: Sequence[_SensitiveNeedle],
    *,
    path: str,
    hits: list[SensitiveValueHit],
) -> None:
    if isinstance(value, Mapping):
        for key, inner in value.items():
            key_text = str(key)
            _scan_jsonable(inner, needles, path=f"{path}.{key_text}", hits=hits)
        return
    if isinstance(value, list):
        for index, inner in enumerate(value):
            _scan_jsonable(inner, needles, path=f"{path}[{index}]", hits=hits)
        return
    if not isinstance(value, str):
        return
    if _path_is_hash_value(path):
        return
    folded = value.casefold()
    compact = compact_for_leak_scan(value)
    for needle in needles:
        if needle.raw in value or needle.folded in folded:
            hits.append(SensitiveValueHit(needle.raw, path))
            continue
        if len(needle.compact) >= 4 and needle.compact in compact:
            hits.append(SensitiveValueHit(needle.raw, path))


def _path_is_hash_value(path: str) -> bool:
    last = path.rsplit(".", 1)[-1]
    return any(last.endswith(suffix) for suffix in _HASH_KEY_SUFFIXES)
