"""Draw curriculum instances through the training path and count tokens.

The path is the training shard path (`datasets.sample_draw`): a registered
generator of the substage, `generate(difficulty, stage digit limits,
_rng=Random(seed))`, `spin_problem_deterministic(seed + SPIN_SEED_OFFSET)`,
then `ProblemFormatter.format`. The seed is the shard sample seed. The DSL
question is the formatted text before `<|S|>`; the DSL answer is the text of
the last `<|A|>...<|/A|>` span without its newlines (STYLE.md §1).

A stage trains on every generator it registers, so the tool path draws every
generator (STYLE.md §6.5): generator j at seed s is `draw_sample(generator_j,
sample_seed=s)`, over the same seeds for every j. Generator 0 (the first
registered name) keeps the draws of the old single-generator path. A draw is
keyed by (stage, lane, seed); `draws_at` checks that the key is unique.

Token counts use the SmolLM2-135M tokenizer with the formatter's special tokens
and the Spec 02 tool tokens `<|tool|>`, `<|/tool|>` (STYLE.md §9).
"""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass

from olympiad_data.datasets.sample_draw import check_draw_keys, draw_sample, stage_generator_names
from olympiad_data.tool_records.instances import instance_key

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

TOKENIZER = "HuggingFaceTB/SmolLM2-135M"
TOOL_TOKENS = ["<|tool|>", "<|/tool|>"]


@dataclass(frozen=True)
class Draw:
    stage: str
    seed: int
    lane: str  # the generator's problem_type
    question: str  # the spun DSL question, no phrase
    answer: str  # the DSL answer
    template: str  # the generator's unspun question_template
    generator: str = ""  # the registered name of the generator that drew it
    gen_index: int = 0  # its position in the stage's registry order
    instance: str = ""  # `instances.instance_key`: the draw's scratchpad and answer, names canonical (the floor's unit)


class Drawer:
    """Training-path draws, with one generator instance cached per (substage,
    generator index)."""

    def __init__(self, difficulty: float = 1.0) -> None:
        import olympiad_data.generators  # noqa: F401  registers every generator
        from olympiad_data.generators.registry import GeneratorRegistry
        from olympiad_data.language import create_spinner
        from olympiad_data.vocab import build_augmented_tokenizer

        self.difficulty = difficulty
        self._registry = GeneratorRegistry
        # the deterministic spin reads only the banks, never the spinner's seed (training builds create_spinner(run seed))
        self._spin = create_spinner(seed=0)
        self._tokenizer, self._formatter = build_augmented_tokenizer(tokenizer_name=TOKENIZER, verbose=False)
        self._tokenizer.add_special_tokens({"additional_special_tokens": TOOL_TOKENS},
                                           replace_additional_special_tokens=False)
        self._names: dict = {}
        self._gens: dict = {}

    def generator_names(self, stage: str) -> tuple:
        """Every generator the stage trains on, in registry order."""
        if stage not in self._names:
            self._names[stage] = tuple(stage_generator_names(stage))
        return self._names[stage]

    def generator(self, stage: str, index: int = 0):
        key = (stage, index)
        if key not in self._gens:
            self._gens[key] = self._registry.get(self.generator_names(stage)[index])
        return self._gens[key]

    def generator_digest(self, stage: str, seeds: int = 32) -> str:
        """sha256 of the draws of seeds 1..`seeds` (question, answer, lane,
        template) of every generator of the stage, generator 0 first. It
        changes when a generator or ANY module it uses changes what it emits
        (REVIEW-2 M-4: hashing the generator's own source missed banks,
        shared bases and helpers). A single-generator stage hashes the same
        bytes as the single-generator digest did, so its value is unchanged."""
        h = hashlib.sha256()
        for index in range(len(self.generator_names(stage))):
            for seed in range(1, seeds + 1):
                d = self.draw(stage, seed, index)
                h.update("\0".join([d.question, d.answer, d.lane, d.template]).encode() + b"\1")
        return h.hexdigest()[:16]

    def draw(self, stage: str, seed: int, generator: int = 0) -> Draw:
        """The instance of sample seed `seed` from generator index `generator`
        of the stage, generated and spun exactly as a training shard draws it
        (`datasets.sample_draw`, REVIEW-2 M-3)."""
        problem, spun = draw_sample(self.generator(stage, generator), self._spin, stage=stage,
                                    difficulty=self.difficulty, sample_seed=seed)
        text = self._formatter.format(spun).text
        answer = text.rsplit("<|A|>", 1)[1].split("<|/A|>", 1)[0].strip("\n")
        return Draw(
            stage=stage,
            seed=seed,
            lane=problem.problem_type,
            question=text.split("\n<|S|>", 1)[0],
            answer=answer,
            template=getattr(problem, "question_template", "") or "",
            generator=self.generator_names(stage)[generator],
            gen_index=generator,
            instance=instance_key(text, answer),
        )

    def draws_at(self, stage: str, seed: int) -> list:
        """The draw of every generator of the stage at `seed`, in generator
        order. Raises the first generator error, and DrawKeyCollision when two
        generators draw one lane (the key (stage, lane, seed) must name one
        instance)."""
        out = [self.draw(stage, seed, j) for j in range(len(self.generator_names(stage)))]
        check_draw_keys(stage, seed, [d.lane for d in out])
        return out

    def draw_lane(self, stage: str, lane: str, seed: int) -> Draw | None:
        """The draw keyed (stage, lane, seed): the draw at `seed` of the one
        generator of the stage that draws `lane` there, or None when no
        generator does. A generator that raises at this seed is passed over;
        when no other generator draws the lane its error is raised, because
        the key may be its draw."""
        found, errors = [], []
        for j in range(len(self.generator_names(stage))):
            try:
                d = self.draw(stage, seed, j)
            except Exception as exc:  # noqa: BLE001  raised below when it can hide the key
                errors.append(exc)
                continue
            if d.lane == lane:
                found.append(d)
        check_draw_keys(stage, seed, [d.lane for d in found])
        if found:
            return found[0]
        if errors:
            raise errors[0]
        return None

    def count(self, text: str) -> int:
        return len(self._tokenizer(text, add_special_tokens=False)["input_ids"])
