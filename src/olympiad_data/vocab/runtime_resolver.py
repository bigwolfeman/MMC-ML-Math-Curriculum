"""Runtime helpers for forward-only compact vocabulary compatibility.

This module is intentionally read-only: it checks compact map lineage and
audits generated training text against a configured map, but it does not write
maps or checkpoints. Map extension remains in ``compact_extend``.
"""

from __future__ import annotations

import inspect
import math
import random
import hashlib
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping, Sequence

import numpy as np

from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY
from olympiad_data.language import create_spinner
from olympiad_data.vocab.compact_extend import VocabMapAppendResult, append_texts_to_vocab_map
from olympiad_data.vocab.compact_tokenizer import VocabMap, load_vocab_map


StageId = int | str


@dataclass(frozen=True, slots=True)
class AppendOnlyPrefixReport:
    """Result of checking that ``new`` is an append-only superset of ``old``."""

    ok: bool
    old_compact_vocab_size: int
    new_compact_vocab_size: int
    appended_full_ids: tuple[int, ...]
    errors: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class MissingTokenContext:
    """First-seen context for a full-token id missing from a compact map."""

    stage: str
    generator: str
    problem_type: str
    full_id: int
    token: str
    text: str
    snippet: str
    sample_index: int
    generation_path: str


@dataclass(frozen=True, slots=True)
class GenerationFailure:
    """A generator surface that failed during audit generation."""

    stage: str
    generator: str
    problem_type: str
    sample_index: int
    generation_path: str
    error_type: str
    error: str


@dataclass(frozen=True, slots=True)
class StageTokenAuditReport:
    """Structured output from auditing generated stage text against a map."""

    map_dir: Path | None
    compact_vocab_size: int
    stages: tuple[str, ...]
    required_full_ids: tuple[int, ...]
    missing_full_ids: tuple[int, ...]
    stage_to_missing_ids: Mapping[str, tuple[int, ...]]
    missing_contexts: tuple[MissingTokenContext, ...]
    failed_generations: tuple[GenerationFailure, ...]
    scanned_surfaces: int


@dataclass(frozen=True, slots=True)
class RuntimeVocabResolution:
    """Resolved compact map for a specific runtime training target."""

    source_map_dir: Path
    target_map_dir: Path
    source_compact_vocab_size: int
    target_compact_vocab_size: int
    audit: StageTokenAuditReport
    append_result: VocabMapAppendResult | None

    @property
    def changed(self) -> bool:
        return self.source_map_dir != self.target_map_dir


def check_append_only_prefix(
    old_map: str | Path | VocabMap,
    new_map: str | Path | VocabMap,
) -> AppendOnlyPrefixReport:
    """Check compact map compatibility without mutating either map.

    Compatibility means:
    - both maps have the same full vocabulary size;
    - the old ``compact_to_full`` array is an exact prefix of the new one;
    - every full id mapped in the old ``full_to_compact`` array still points to
      the same compact id in the new map.
    """

    old = _coerce_vocab_map(old_map)
    new = _coerce_vocab_map(new_map)
    errors: list[str] = []

    if old.full_size != new.full_size:
        errors.append(
            f"full vocab size mismatch: old={old.full_size}, new={new.full_size}"
        )

    if old.compact_size > new.compact_size:
        errors.append(
            "new compact vocab is smaller than old: "
            f"old={old.compact_size}, new={new.compact_size}"
        )

    prefix_len = min(old.compact_size, new.compact_size)
    if not np.array_equal(
        old.compact_to_full[:prefix_len],
        new.compact_to_full[:prefix_len],
    ):
        mismatch = np.flatnonzero(
            old.compact_to_full[:prefix_len] != new.compact_to_full[:prefix_len]
        )
        first = int(mismatch[0]) if mismatch.size else 0
        errors.append(
            "compact_to_full prefix mismatch at compact id "
            f"{first}: old_full={int(old.compact_to_full[first])}, "
            f"new_full={int(new.compact_to_full[first])}"
        )
    elif old.compact_size <= new.compact_size and not np.array_equal(
        old.compact_to_full, new.compact_to_full[: old.compact_size]
    ):
        errors.append("compact_to_full old map is not an exact prefix of new map")

    if old.full_size == new.full_size:
        mapped_old = np.flatnonzero(old.full_to_compact >= 0)
        changed = mapped_old[
            old.full_to_compact[mapped_old] != new.full_to_compact[mapped_old]
        ]
        if changed.size:
            full_id = int(changed[0])
            errors.append(
                "full_to_compact changed for old full id "
                f"{full_id}: old_compact={int(old.full_to_compact[full_id])}, "
                f"new_compact={int(new.full_to_compact[full_id])}"
            )

    appended = (
        tuple(int(x) for x in new.compact_to_full[old.compact_size :].tolist())
        if old.compact_size <= new.compact_size
        else ()
    )
    return AppendOnlyPrefixReport(
        ok=not errors,
        old_compact_vocab_size=old.compact_size,
        new_compact_vocab_size=new.compact_size,
        appended_full_ids=appended,
        errors=tuple(errors),
    )


def require_append_only_prefix(
    old_map: str | Path | VocabMap,
    new_map: str | Path | VocabMap,
) -> AppendOnlyPrefixReport:
    """Return the prefix report or raise ``ValueError`` with concrete errors."""

    report = check_append_only_prefix(old_map, new_map)
    if not report.ok:
        raise ValueError(
            "compact vocab maps are not append-only compatible: "
            + "; ".join(report.errors)
        )
    return report


def resolve_runtime_vocab_map(
    *,
    tokenizer: Any,
    source_map_dir: str | Path,
    stage_ids: Sequence[StageId] | None,
    formatter: Any | None = None,
    auto_upgrade: bool = True,
    auto_map_root: str | Path = "data/vocab_map/auto",
    samples_per_problem_type: int = 16,
    default_generation_samples: int = 32,
    seed: int = 123,
    difficulty: float = DEFAULT_GENERATION_DIFFICULTY,
    fail_on_generation_error: bool = True,
) -> RuntimeVocabResolution:
    """Resolve a forward-only compact map for the stages about to train.

    The source map is never modified. If generated training text requires
    missing full-token ids and ``auto_upgrade`` is true, an append-only child map
    is written under ``auto_map_root`` and returned as the runtime target.
    """

    source_map_path = Path(source_map_dir)
    source_map = load_vocab_map(source_map_path)
    audit = audit_stage_tokens(
        tokenizer=tokenizer,
        map_dir=source_map_path,
        vocab_map=source_map,
        formatter=formatter,
        stage_ids=stage_ids,
        samples_per_problem_type=samples_per_problem_type,
        default_generation_samples=default_generation_samples,
        seed=seed,
        difficulty=difficulty,
    )
    if fail_on_generation_error and audit.failed_generations:
        first = audit.failed_generations[0]
        raise RuntimeError(
            "runtime vocab audit failed during generation: "
            f"stage={first.stage}, generator={first.generator}, "
            f"problem_type={first.problem_type}, error={first.error_type}: {first.error}"
        )

    if not audit.missing_full_ids:
        return RuntimeVocabResolution(
            source_map_dir=source_map_path,
            target_map_dir=source_map_path,
            source_compact_vocab_size=source_map.compact_size,
            target_compact_vocab_size=source_map.compact_size,
            audit=audit,
            append_result=None,
        )

    if not auto_upgrade:
        missing = ", ".join(
            f"{ctx.full_id}:{ctx.text!r}" for ctx in audit.missing_contexts[:8]
        )
        raise RuntimeError(
            "runtime compact vocab audit found unmapped token ids and "
            f"auto-upgrade is disabled: {missing}"
        )

    context_texts = _texts_for_missing_contexts(audit.missing_contexts)
    target_map_dir = _auto_map_dir(
        source_map_path=source_map_path,
        auto_map_root=Path(auto_map_root),
        stage_ids=audit.stages,
        missing_full_ids=audit.missing_full_ids,
        context_texts=context_texts,
    )
    append_result = append_texts_to_vocab_map(
        tokenizer=tokenizer,
        map_dir=source_map_path,
        out_dir=target_map_dir,
        texts=context_texts,
        reason=(
            "runtime forward-compat compact map for stages "
            + ",".join(audit.stages[:24])
            + ("..." if len(audit.stages) > 24 else "")
        ),
    )
    require_append_only_prefix(source_map_path, append_result.out_dir)
    return RuntimeVocabResolution(
        source_map_dir=source_map_path,
        target_map_dir=append_result.out_dir,
        source_compact_vocab_size=source_map.compact_size,
        target_compact_vocab_size=append_result.new_compact_vocab_size,
        audit=audit,
        append_result=append_result,
    )


def enumerate_runtime_stage_ids(
    stage_ids: Sequence[StageId] | None = None,
) -> tuple[StageId, ...]:
    """Enumerate parent stages/substages in deterministic curriculum order.

    Passing a parent stage with substages, such as ``64``, expands to its
    concrete substages. This lets callers ask for "Stage 64" while auditing the
    actual generator surfaces registered under ``64.1`` through ``64.13``.
    """

    from olympiad_data.curriculum.stages import STAGE_CONFIGS, SUBSTAGE_CONFIGS

    deprecated = _deprecated_stage_ids()
    if stage_ids is None:
        candidates: list[StageId] = list(STAGE_CONFIGS.keys())
        candidates.extend(s for s in SUBSTAGE_CONFIGS.keys() if s not in deprecated)
        return tuple(sorted(candidates, key=_stage_sort_key))

    expanded: list[StageId] = []
    for stage in stage_ids:
        expanded.extend(_expand_stage_id(stage, SUBSTAGE_CONFIGS, deprecated))
    return tuple(dict.fromkeys(expanded))


def audit_stage_tokens(
    *,
    tokenizer: Any,
    map_dir: str | Path | None = None,
    vocab_map: VocabMap | None = None,
    formatter: Any | None = None,
    stage_ids: Sequence[StageId] | None = None,
    samples_per_problem_type: int = 128,
    default_generation_samples: int = 256,
    seed: int = 123,
    difficulty: float = DEFAULT_GENERATION_DIFFICULTY,
    max_contexts_per_token: int = 3,
) -> StageTokenAuditReport:
    """Audit deterministic generated text for full-token ids missing from a map.

    The scan covers every generator for each selected stage/substage, every
    declared ``problem_type`` for each generator, plus default generation with
    ``problem_type=None``. Text is spun and formatted through the same
    ``WordSpinner`` and ``ProblemFormatter`` surface used by training.
    """

    if samples_per_problem_type < 1:
        raise ValueError("samples_per_problem_type must be >= 1")
    if default_generation_samples < 1:
        raise ValueError("default_generation_samples must be >= 1")
    if max_contexts_per_token < 1:
        raise ValueError("max_contexts_per_token must be >= 1")
    if vocab_map is None:
        if map_dir is None:
            raise ValueError("either map_dir or vocab_map is required")
        vocab_map = load_vocab_map(map_dir)

    if formatter is None:
        from olympiad_data.core.formatter import ProblemFormatter

        formatter = ProblemFormatter()

    # Import package for registration side effects before reading the registry.
    import olympiad_data.generators  # noqa: F401
    from olympiad_data.curriculum.stages import get_stage_config
    from olympiad_data.generators.registry import GeneratorRegistry

    stages = enumerate_runtime_stage_ids(stage_ids)
    spinner = create_spinner(seed=seed)
    required_ids: set[int] = set()
    stage_missing: dict[str, set[int]] = {}
    contexts_by_id: dict[int, list[MissingTokenContext]] = {}
    failures: list[GenerationFailure] = []
    scanned = 0

    for stage in stages:
        stage_text = str(stage)
        generator_names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not generator_names:
            continue

        max_digits, min_digits = _stage_digit_bounds(get_stage_config, stage)
        default_samples_per_generator = max(
            1,
            math.ceil(default_generation_samples / len(generator_names)),
        )

        for generator_name in generator_names:
            generator = GeneratorRegistry.get(generator_name)
            problem_types = tuple(dict.fromkeys(getattr(generator, "problem_types", ()) or ()))
            surfaces: list[tuple[str | None, int, str]] = []
            for problem_type in problem_types:
                for sample_index in range(samples_per_problem_type):
                    surfaces.append((str(problem_type), sample_index, "problem_type"))
            for sample_index in range(default_samples_per_generator):
                surfaces.append((None, sample_index, "default"))

            for problem_type, sample_index, generation_path in surfaces:
                call_seed = _sample_seed(
                    seed,
                    stage_text,
                    generator_name,
                    problem_type,
                    sample_index,
                    generation_path,
                )
                try:
                    problem = _generate_problem(
                        generator=generator,
                        problem_type=problem_type,
                        difficulty=difficulty,
                        max_digits=max_digits,
                        min_digits=min_digits,
                        seed=call_seed,
                    )
                    formatted = formatter.format(spinner.spin_problem(problem))
                    token_ids, offsets = _tokenize_with_offsets(tokenizer, formatted.text)
                    scanned += 1
                except Exception as exc:  # keep independent surfaces auditable
                    failures.append(
                        GenerationFailure(
                            stage=stage_text,
                            generator=generator_name,
                            problem_type=problem_type or "<default>",
                            sample_index=sample_index,
                            generation_path=generation_path,
                            error_type=type(exc).__name__,
                            error=str(exc),
                        )
                    )
                    continue

                required_ids.update(token_ids)
                missing_ids = _missing_ids(vocab_map, token_ids)
                if not missing_ids:
                    continue
                stage_missing.setdefault(stage_text, set()).update(missing_ids)
                for full_id in missing_ids:
                    contexts = contexts_by_id.setdefault(full_id, [])
                    if len(contexts) >= max_contexts_per_token:
                        continue
                    contexts.append(
                        MissingTokenContext(
                            stage=stage_text,
                            generator=generator_name,
                            problem_type=problem_type or getattr(problem, "problem_type", "<default>"),
                            full_id=int(full_id),
                            token=str(tokenizer.convert_ids_to_tokens(int(full_id))),
                            text=str(tokenizer.decode([int(full_id)])),
                            snippet=_snippet_for_token(
                                formatted.text,
                                token_ids,
                                offsets,
                                int(full_id),
                            ),
                            sample_index=sample_index,
                            generation_path=generation_path,
                        )
                    )

    stage_to_missing_ids = MappingProxyType(
        {
            stage: tuple(sorted(ids))
            for stage, ids in sorted(
                stage_missing.items(),
                key=lambda item: _stage_sort_key(item[0]),
            )
        }
    )
    missing_full_ids = tuple(sorted(contexts_by_id))
    contexts = tuple(
        context
        for full_id in missing_full_ids
        for context in contexts_by_id[full_id]
    )
    return StageTokenAuditReport(
        map_dir=Path(map_dir) if map_dir is not None else None,
        compact_vocab_size=vocab_map.compact_size,
        stages=tuple(str(stage) for stage in stages),
        required_full_ids=tuple(sorted(required_ids)),
        missing_full_ids=missing_full_ids,
        stage_to_missing_ids=stage_to_missing_ids,
        missing_contexts=contexts,
        failed_generations=tuple(failures),
        scanned_surfaces=scanned,
    )


def _coerce_vocab_map(value: str | Path | VocabMap) -> VocabMap:
    if isinstance(value, VocabMap):
        return value
    return load_vocab_map(value)


def _texts_for_missing_contexts(contexts: Sequence[MissingTokenContext]) -> tuple[str, ...]:
    texts: list[str] = []
    seen: set[str] = set()
    for context in contexts:
        text = context.snippet or context.text
        if text and text not in seen:
            seen.add(text)
            texts.append(text)
    return tuple(texts)


def _auto_map_dir(
    *,
    source_map_path: Path,
    auto_map_root: Path,
    stage_ids: Sequence[str],
    missing_full_ids: Sequence[int],
    context_texts: Sequence[str],
) -> Path:
    digest = hashlib.sha256()
    digest.update(str(source_map_path).encode("utf-8"))
    digest.update(b"\0")
    for stage_id in stage_ids:
        digest.update(str(stage_id).encode("utf-8"))
        digest.update(b"\0")
    for full_id in missing_full_ids:
        digest.update(str(int(full_id)).encode("ascii"))
        digest.update(b"\0")
    for text in context_texts:
        digest.update(text.encode("utf-8"))
        digest.update(b"\0")
    return auto_map_root / f"{source_map_path.name}_runtime_{digest.hexdigest()[:12]}"


def _deprecated_stage_ids() -> set[str]:
    try:
        from olympiad_data.curriculum.stages import _get_deprecated_stages
    except ImportError:
        return set()
    return {str(stage) for stage in _get_deprecated_stages()}


def _expand_stage_id(
    stage: StageId,
    substages: Mapping[str, Any],
    deprecated: set[str],
) -> list[StageId]:
    text = str(stage)
    if text.isdigit():
        prefix = f"{int(text)}."
        children = [
            key
            for key in substages
            if key.startswith(prefix) and key not in deprecated
        ]
        if children:
            return sorted(children, key=_stage_sort_key)
        return [int(text)]
    return [stage]


def _stage_sort_key(stage: StageId) -> tuple[int, ...]:
    parts: list[int] = []
    for piece in str(stage).split("."):
        if piece.isdigit():
            parts.append(int(piece))
        else:
            parts.append(10_000)
            parts.extend(ord(char) for char in piece)
    return tuple(parts)


def _stage_digit_bounds(
    get_stage_config: Any,
    stage: StageId,
) -> tuple[int | None, int | None]:
    try:
        config = get_stage_config(stage)
    except (KeyError, AttributeError):
        return None, None
    return getattr(config, "max_digits", None), getattr(config, "min_digits", None)


def _sample_seed(
    seed: int,
    stage: str,
    generator: str,
    problem_type: str | None,
    sample_index: int,
    generation_path: str,
) -> int:
    text = (
        f"{seed}|{stage}|{generator}|{problem_type or '<default>'}|"
        f"{sample_index}|{generation_path}"
    )
    value = 0x345678
    for char in text:
        value = ((value * 1_000_003) ^ ord(char)) & 0xFFFFFFFF
    return value


def _generate_problem(
    *,
    generator: Any,
    problem_type: str | None,
    difficulty: float,
    max_digits: int | None,
    min_digits: int | None,
    seed: int,
) -> Any:
    kwargs: dict[str, Any] = {
        "problem_type": problem_type,
        "difficulty": difficulty,
        "max_digits": max_digits,
        "min_digits": min_digits,
    }
    signature = inspect.signature(generator.generate)
    accepts_var_kwargs = any(
        param.kind == inspect.Parameter.VAR_KEYWORD
        for param in signature.parameters.values()
    )
    if "_rng" in signature.parameters or accepts_var_kwargs:
        kwargs["_rng"] = random.Random(seed)
    if not accepts_var_kwargs:
        kwargs = {
            key: value
            for key, value in kwargs.items()
            if key in signature.parameters
        }

    state = random.getstate()
    random.seed(seed)
    try:
        return generator.generate(**kwargs)
    finally:
        random.setstate(state)


def _tokenize_with_offsets(
    tokenizer: Any,
    text: str,
) -> tuple[list[int], list[tuple[int, int]]]:
    if hasattr(tokenizer, "__call__"):
        encoded = tokenizer(
            text,
            return_tensors=None,
            return_offsets_mapping=True,
            add_special_tokens=True,
        )
        token_ids = [int(token_id) for token_id in encoded["input_ids"]]
        raw_offsets = encoded.get("offset_mapping") or [(0, 0)] * len(token_ids)
        offsets = [(int(start), int(end)) for start, end in raw_offsets]
    else:
        token_ids = [
            int(token_id)
            for token_id in tokenizer.encode(text, add_special_tokens=True)
        ]
        offsets = [(0, 0)] * len(token_ids)

    eos_id = getattr(tokenizer, "eos_token_id", None)
    if eos_id is not None and token_ids and token_ids[-1] != int(eos_id):
        token_ids.append(int(eos_id))
        offsets.append((len(text), len(text)))
    return token_ids, offsets


def _missing_ids(vocab_map: VocabMap, token_ids: Sequence[int]) -> tuple[int, ...]:
    missing: set[int] = set()
    for full_id in token_ids:
        if full_id < 0 or full_id >= vocab_map.full_size:
            raise ValueError(
                f"token id {full_id} is outside map full vocab size "
                f"{vocab_map.full_size}"
            )
        if int(vocab_map.full_to_compact[int(full_id)]) < 0:
            missing.add(int(full_id))
    return tuple(sorted(missing))


def _snippet_for_token(
    text: str,
    token_ids: Sequence[int],
    offsets: Sequence[tuple[int, int]],
    full_id: int,
    radius: int = 48,
) -> str:
    for token_id, (start, end) in zip(token_ids, offsets, strict=False):
        if int(token_id) != full_id:
            continue
        if start == end:
            return text[max(0, start - radius) : min(len(text), end + radius)]
        return text[max(0, start - radius) : min(len(text), end + radius)]
    return ""
