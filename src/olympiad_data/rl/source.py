"""Compile configured problem sources into RL rollout tasks."""

from __future__ import annotations

import hashlib
import inspect
import random
from dataclasses import dataclass
from typing import Sequence

import olympiad_data.generators  # noqa: F401 - imports generator registrations
from olympiad_data.certification import CertificationReport, build_certification_report
from olympiad_data.certification.errors import CertificationError
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner
from olympiad_data.rl.prompt_adapters import adapt_public_question
from olympiad_data.rl.rollout import RolloutTask
from olympiad_data.rl.security import public_question_contains_answer_echo
from olympiad_data.rl.selection import SourceSelection


@dataclass(frozen=True, slots=True)
class CompiledRolloutSource:
    task: RolloutTask
    raw_problem: Problem
    certification_report: CertificationReport | None
    selected_stage: str
    generator_name: str
    source_index: int


def compile_source_tasks(
    source: SourceSelection,
    *,
    count: int,
    split: str = "sample",
    recipe_id: str,
) -> tuple[CompiledRolloutSource, ...]:
    """Compile deterministic rollout tasks from a stage-bundle source."""

    if count < 1:
        raise ValueError("count must be >= 1")
    if source.kind == "fixed_tasks":
        return _compile_fixed_source_tasks(source, count=count, split=split, recipe_id=recipe_id)
    stages = _stages_for_split(source, split)
    compiled: list[CompiledRolloutSource] = []
    attempts = 0
    max_attempts = count * source.max_retries
    while len(compiled) < count and attempts < max_attempts:
        index = len(compiled)
        attempt = attempts
        attempts += 1
        stage = _select_stage(stages, source.seed, index, attempt)
        generator_name = _select_generator_name(stage, source.generator_name, source.seed, index, attempt)
        generator = GeneratorRegistry.get(generator_name)
        seed = _seed_int(source.seed, recipe_id, split, index, attempt, stage, generator_name)
        problem = _generate_problem(
            generator,
            source.problem_type,
            source.difficulty,
            generator_seed=_seed_int(seed, "generator"),
        )
        report = _certify_problem(problem, source)
        if source.require_certification and report is not None and not report.accepted:
            if attempts >= max_attempts:
                report.raise_for_rejection()
            continue
        public_question = _public_question_text(
            problem,
            spinner_seed=_seed_int(seed, "spinner"),
        )
        public_question = _adapt_public_question(
            source,
            public_question,
            seed=_seed_int(seed, "prompt_adapter"),
        )
        _validate_public_question(public_question, problem.answer)
        compiled.append(
            CompiledRolloutSource(
                task=RolloutTask(
                    recipe_id=recipe_id,
                    problem=public_question,
                    answer=str(problem.answer),
                    stage_id=str(problem.stage),
                    problem_type=problem.problem_type,
                    seed=seed,
                ),
                raw_problem=problem,
                certification_report=report,
                selected_stage=stage,
                generator_name=generator_name,
                source_index=index,
            )
        )
    if len(compiled) != count:
        raise CertificationError(
            f"compiled {len(compiled)} of {count} requested RL tasks after {attempts} attempts"
        )
    return tuple(compiled)


def compile_selected_rollout_source(
    source: SourceSelection,
    *,
    count: int,
    split: str,
    recipe_id: str,
) -> tuple[CompiledRolloutSource, ...]:
    return compile_source_tasks(source, count=count, split=split, recipe_id=recipe_id)


def _compile_fixed_source_tasks(
    source: SourceSelection,
    *,
    count: int,
    split: str,
    recipe_id: str,
) -> tuple[CompiledRolloutSource, ...]:
    tasks = source.sample_tasks if split == "sample" else source.eval_tasks if split == "eval" else None
    if tasks is None:
        raise ValueError("split must be 'sample' or 'eval'")
    if not tasks:
        raise ValueError(f"source.{split}_tasks cannot be empty")
    compiled: list[CompiledRolloutSource] = []
    for index in range(count):
        task_spec = tasks[index % len(tasks)]
        seed = task_spec.seed
        if seed is None:
            seed = _seed_int(source.seed, recipe_id, split, index, task_spec.problem, task_spec.answer)
        public_question = _adapt_public_question(
            source,
            task_spec.problem,
            seed=_seed_int(seed, "prompt_adapter"),
        )
        _validate_public_question(public_question, task_spec.answer)
        stage_id = task_spec.stage_id or "fixed"
        problem_type = task_spec.problem_type or "fixed_task"
        raw_problem = Problem(
            question_template=task_spec.problem,
            steps=(),
            answer=task_spec.answer,
            stage=0,
            domain=Domain.ARITHMETIC,
            problem_type=problem_type,
            difficulty=1.0,
        )
        compiled.append(
            CompiledRolloutSource(
                task=RolloutTask(
                    recipe_id=recipe_id,
                    problem=public_question,
                    answer=task_spec.answer,
                    stage_id=stage_id,
                    problem_type=problem_type,
                    seed=seed,
                ),
                raw_problem=raw_problem,
                certification_report=None,
                selected_stage=stage_id,
                generator_name="fixed_tasks",
                source_index=index,
            )
        )
    return tuple(compiled)


def _stages_for_split(source: SourceSelection, split: str) -> tuple[str, ...]:
    if split == "sample":
        return source.sample_stages
    if split == "eval":
        return source.eval_stages
    raise ValueError("split must be 'sample' or 'eval'")


def _select_stage(stages: Sequence[str], base_seed: int | None, index: int, attempt: int) -> str:
    if not stages:
        raise ValueError("source stage list cannot be empty")
    rng = random.Random(_seed_int(base_seed, "stage", index, attempt))
    return stages[rng.randrange(len(stages))]


def _select_generator_name(
    stage: str,
    configured_name: str | None,
    base_seed: int | None,
    index: int,
    attempt: int,
) -> str:
    if configured_name is not None:
        GeneratorRegistry.get_class(configured_name)
        return configured_name
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    if not names:
        raise KeyError(f"no generators registered for RL source stage {stage!r}")
    rng = random.Random(_seed_int(base_seed, "generator_name", stage, index, attempt))
    return str(names[rng.randrange(len(names))])


def _generate_problem(
    generator,
    problem_type: str | None,
    difficulty: float,
    *,
    generator_seed: int,
) -> Problem:
    rng = random.Random(generator_seed)
    signature = inspect.signature(generator.generate)
    accepts_rng = "_rng" in signature.parameters or any(
        parameter.kind is inspect.Parameter.VAR_KEYWORD
        for parameter in signature.parameters.values()
    )
    if accepts_rng:
        return generator.generate(problem_type=problem_type, difficulty=difficulty, _rng=rng)
    return generator.generate(problem_type=problem_type, difficulty=difficulty)


def _certify_problem(problem: Problem, source: SourceSelection) -> CertificationReport | None:
    if not source.require_certification and source.required_level is None and source.certification_policy is None:
        return None
    return build_certification_report(
        problem,
        required_level=source.required_level,
        policy=source.certification_policy,
        use_z3=source.use_z3,
    )


def _public_question_text(problem: Problem, *, spinner_seed: int) -> str:
    spinner = WordSpinner(PHRASE_BANKS, seed=spinner_seed, strict=True)
    spun = spinner.spin_problem(problem)
    formatted = ProblemFormatter(format_mode="structured").format(spun)
    question = formatted.question_text.strip()
    if question.startswith("<|P|>"):
        question = question[len("<|P|>") :].strip()
    return question


def _adapt_public_question(source: SourceSelection, question: str, *, seed: int) -> str:
    return adapt_public_question(
        question,
        seed=seed,
        prompt_adapter=source.prompt_adapter,
        distractor_policy=source.distractor_policy,
    )


def _validate_public_question(question: str, answer: str) -> None:
    forbidden = ("{{", "}}", "<|S|>", "<|A|>", "<|T|>")
    for marker in forbidden:
        if marker in question:
            raise ValueError(f"public RL question contains forbidden marker {marker!r}")
    answer_text = str(answer).strip()
    if public_question_contains_answer_echo(question, answer_text):
        raise ValueError("public RL question appears to contain the hidden answer")


def _seed_int(*parts: object) -> int:
    payload = "|".join("None" if part is None else str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")
