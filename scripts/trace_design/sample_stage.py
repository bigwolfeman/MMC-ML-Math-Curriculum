"""Print real training-path records for a curriculum substage, for trace design.

Runs the same path the shard builder runs: registry generator ->
WordSpinner.spin_problem -> ProblemFormatter.format, then counts tokens under
the SmolLM2-135M tokenizer augmented with the formatter's special tokens plus
the Spec 02 tool tokens. Nothing here is written to disk. A stage that
registers several generators trains on all of them, so every seed prints the
draw of every generator (STYLE.md §6.5), generator 0 first.

Usage:
    ./.venv/bin/python scripts/trace_design/sample_stage.py 3.3 --seeds 1 2 3
    ./.venv/bin/python scripts/trace_design/sample_stage.py 3.3 --payload
    ./.venv/bin/python scripts/trace_design/sample_stage.py --count path/to/record.txt

`--count` tokenizes a hand-written record (for example a proposed tool record)
under the same tokenizer and prints the count.
"""
from __future__ import annotations

import argparse
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

TOKENIZER = "HuggingFaceTB/SmolLM2-135M"
TOOL_TOKENS = ["<|tool|>", "<|/tool|>"]  # Spec 02 §2.3


def build_tokenizer():
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, formatter = build_augmented_tokenizer(tokenizer_name=TOKENIZER, verbose=False)
    tokenizer.add_special_tokens({"additional_special_tokens": TOOL_TOKENS}, replace_additional_special_tokens=False)
    return tokenizer, formatter


def count(tokenizer, text: str) -> int:
    return len(tokenizer(text, add_special_tokens=False)["input_ids"])


_SPINNER = None


def training_problem(generator, stage: str, seed: int, difficulty: float = 1.0):
    """The generator's instance of sample seed `seed`, as a training shard
    generates it (`datasets.sample_draw.generate_sample`: stage digit limits,
    `_rng=Random(seed)`)."""
    from olympiad_data.datasets.sample_draw import generate_sample

    return generate_sample(generator, stage=stage, difficulty=difficulty, rng=random.Random(seed))


def training_spin(problem, seed: int):
    """The spun problem of sample seed `seed`, as a training shard spins it
    (`datasets.sample_draw.spin_sample`, `spin_problem_deterministic`)."""
    global _SPINNER
    from olympiad_data.datasets.sample_draw import spin_sample

    if _SPINNER is None:
        from olympiad_data.language import create_spinner

        _SPINNER = create_spinner(seed=0)
    return spin_sample(_SPINNER, problem, sample_seed=seed)


def training_draw(generator, stage: str, seed: int, difficulty: float = 1.0) -> tuple:
    """(problem, spun problem) of sample seed `seed`, drawn and spun exactly as
    a training shard draws it (`datasets.sample_draw.draw_sample`). Every
    trace-design script draws here, so the linter's L12 question, the emitter
    and training agree (REVIEW-2 M-3)."""
    problem = training_problem(generator, stage, seed, difficulty)
    return problem, training_spin(problem, seed)


def sample(stage_id: str, seeds: list[int], difficulty: float, show_payload: bool) -> None:
    import olympiad_data.generators  # noqa: F401  registers every generator
    from olympiad_data.generators.registry import GeneratorRegistry
    from olympiad_data.datasets.sample_draw import stage_generator_names

    try:
        names = stage_generator_names(stage_id)
    except KeyError:
        raise SystemExit(f"no generator registered for stage {stage_id!r}")
    generators = [GeneratorRegistry.get(name) for name in names]
    tokenizer, formatter = build_tokenizer()
    for index, (name, generator) in enumerate(zip(names, generators)):
        print(f"stage {stage_id}  generator {index} {name}  class {type(generator).__module__}.{type(generator).__name__}")
    for seed in seeds:
        for index, (name, generator) in enumerate(zip(names, generators)):
            problem, spun = training_draw(generator, stage_id, seed, difficulty)
            formatted = formatter.format(spun)
            print(f"\n===== seed {seed}  generator {index} {name}  lane {problem.problem_type}  "
                  f"tokens {count(tokenizer, formatted.text)}  answer {problem.answer!r}")
            print(formatted.text)
            if show_payload:
                print(f"--- cert_payload: {getattr(problem, 'cert_payload', None)!r}")
                print(f"--- numeric_answer: {problem.numeric_answer!r}  symbolic_answer: {problem.symbolic_answer!r}")


def hold_machine_lock():
    """Serialize runs across concurrent design agents.

    The workstation's GPU is training; parallel CPU-heavy imports under that
    load are the UPS failure mode. One sampler runs at a time, single-threaded.
    """
    import fcntl

    handle = open("/tmp/olympiad-trace-design-sampler.lock", "w")
    fcntl.flock(handle, fcntl.LOCK_EX)
    return handle


def main() -> None:
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    _lock = hold_machine_lock()  # noqa: F841  held until the process exits
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", nargs="?")
    parser.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    parser.add_argument("--difficulty", type=float, default=1.0)
    parser.add_argument("--payload", action="store_true", help="also print cert_payload and typed answers")
    parser.add_argument("--count", metavar="FILE", help="count tokens of a hand-written record instead")
    args = parser.parse_args()
    if args.count:
        tokenizer, _ = build_tokenizer()
        print(count(tokenizer, Path(args.count).read_text()))
        return
    if not args.stage:
        parser.error("give a stage id or --count FILE")
    sample(args.stage, args.seeds, args.difficulty, args.payload)


if __name__ == "__main__":
    main()
