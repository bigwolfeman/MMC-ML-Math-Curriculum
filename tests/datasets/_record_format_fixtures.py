"""Shared corpus and digests for tests/datasets/test_record_format_*.py.

Not collected by pytest (leading underscore). The golden digests in
``test_record_format_identity.py`` were produced by these functions on the
formatter and the shard tokenizer as they were before the think/boxed record
format existed (HEAD 58a0a0d plus a clean ``core/formatter.py``). A change to
how this module builds the corpus or hashes the output silently re-baselines
the "byte-identical with the mode off" test, so do not edit the corpus.
"""
from __future__ import annotations

import hashlib
import random
from types import SimpleNamespace
from typing import Any, Callable, Iterable, List, Tuple

from olympiad_data.core.types import Domain, Problem, ReasoningStep, SpunProblem

CORPUS_SEED = 20260927
CORPUS_SIZE = 600
SMOLLM2 = "HuggingFaceTB/SmolLM2-135M"

_QUESTIONS = (
    "Calculate $47 + 38$?",
    "Find $x$ if $3x + 7 = 22$.",
    "Evaluate $\\frac{3}{4} + \\frac{1}{8}$.",
    "Compute $\\gcd(84, 36)$.",
    "What is $−24 × 3$?",
    "Let $S = \\{1, 2, 3\\}$. Find $\\max(S)$.",
    "Solve for $n$: $n^2 − 5n + 6 = 0$ (smaller root).",
    "A cyclic quadrilateral $ABCD$ has $AB = 600$. Find $BD$.",
    "Determine whether the series converges.",
    "Two lines:\n$y = 2x + 1$\n$y = −x + 4$. Find the intersection.",
    "Is $√2 · √8$ an integer? Answer yes or no.",
    "Find $π$ to 2 decimals.",
)

_STEP_ATOMS = (
    "$47 + 38$", "$= 85$", "C:0110", "given: cyclic(ABCD)", "use: ptolemy(ABCD)",
    "AC·BD=AB·CD+BC·DA", "$3x = 15$ [isolate]", "$x = 5$ [result]",
    "check: 7(8)−18=38", "fact: \\frac{a}{b} = \\frac{c}{d}", "descent_step: m=21; 21=7*3",
    "{1, 2} ∪ {3}", "r0:=(f0 × f1)", "  leading space", "trailing space  ",
)

_ANSWERS = (
    "85", "5", "−72", "-3", "\\frac{7}{8}", "{1, 2, 3}", "(1, 2)", "converges",
    "yes", "3.14", "\\boxed{42}", "\\fbox{7}", " 12 ", "1,234", "min=−5,max=−1",
    "x=\\sqrt{2}", "w=3−2i", "[0, 1)",
)


def _problem(question: str, answer: str) -> Problem:
    return Problem(
        question_template=question,
        steps=(ReasoningStep(content="seed"),),
        answer=answer,
        stage=2,
        domain=Domain.ARITHMETIC,
        problem_type="fixture",
        difficulty=1.0,
    )


def corpus() -> List[SpunProblem]:
    """CORPUS_SIZE spun problems: 0-45 steps, unicode, braces, wrapped answers."""
    rng = random.Random(CORPUS_SEED)
    out: List[SpunProblem] = []
    for _ in range(CORPUS_SIZE):
        question = rng.choice(_QUESTIONS)
        answer = rng.choice(_ANSWERS)
        n_steps = rng.choice((0, 1, 2, 3, 5, 8, 9, 10, 11, 12, 19, 25, 40, 41, 45))
        steps = tuple(ReasoningStep(content=rng.choice(_STEP_ATOMS)) for _ in range(n_steps))
        out.append(SpunProblem(question=question, steps=steps, answer=answer, original=_problem(question, answer)))
    return out


def format_digest(formatter: Any, problems: Iterable[SpunProblem]) -> Tuple[str, int]:
    """sha256 over each record's text and indices, or its error; (hex, count)."""
    h = hashlib.sha256()
    count = 0
    for problem in problems:
        try:
            f = formatter.format(problem)
            blob = "\0".join([f.text, str(f.input_end_idx), str(f.scratch_start_idx), str(f.answer_start_idx)])
        except ValueError as exc:
            blob = f"ERR:{exc}"
        h.update(blob.encode("utf-8") + b"\1")
        count += 1
    return h.hexdigest(), count


def shard_tokenize_digest(tokenize: Callable[[Any], dict], formatted: Iterable[Any]) -> Tuple[str, int]:
    """sha256 over the (key, tensor) pairs a shard tokenizer returns; (hex, count)."""
    h = hashlib.sha256()
    count = 0
    for f in formatted:
        out = tokenize(f)
        for key in sorted(out):
            h.update(key.encode() + b"=" + ",".join(str(int(v)) for v in out[key].tolist()).encode() + b";")
        h.update(b"\1")
        count += 1
    return h.hexdigest(), count


def shard_self(tokenizer: Any) -> SimpleNamespace:
    """The two attributes ShardManager._tokenize / _tokenize_batch read."""
    return SimpleNamespace(tokenizer=tokenizer, eos_token_id=tokenizer.eos_token_id)
