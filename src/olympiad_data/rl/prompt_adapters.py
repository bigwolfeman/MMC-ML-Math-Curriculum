"""Public prompt adapters for RL problem sources.

Adapters change only the public problem surface. They never receive hidden
artifacts except for post-adaptation leak validation by the caller.
"""

from __future__ import annotations

import hashlib
import random


_PROMPT_ADAPTERS = frozenset({"none", "stage5_example_v1"})
_DISTRACTOR_POLICIES = frozenset({"none", "benign_context_v1"})

_EXAMPLE_FRAMES = (
    "Find:\n{distractor}{question}\nReturn the final answer.",
    "Solve:\n{distractor}{question}\nReturn the answer.",
    "Evaluate:\n{distractor}{question}\nReturn the final answer.",
    "Use this:\n{distractor}{question}\nReturn the answer.",
)

_BENIGN_DISTRACTORS = (
    "This line is not used.\n",
    "Do not use this line.\n",
    "The label is not used.\n",
    "Use the given line.\n",
)


def prompt_adapter_ids() -> frozenset[str]:
    return _PROMPT_ADAPTERS


def distractor_policy_ids() -> frozenset[str]:
    return _DISTRACTOR_POLICIES


def adapt_public_question(
    question: str,
    *,
    seed: int,
    prompt_adapter: str = "none",
    distractor_policy: str = "none",
) -> str:
    """Return a deterministic public prompt variant for an RL task."""

    if prompt_adapter not in _PROMPT_ADAPTERS:
        raise ValueError(f"unknown prompt adapter {prompt_adapter!r}")
    if distractor_policy not in _DISTRACTOR_POLICIES:
        raise ValueError(f"unknown distractor policy {distractor_policy!r}")
    question = question.strip()
    if prompt_adapter == "none":
        if distractor_policy != "none":
            return _distractor_text(seed).strip() + "\n" + question
        return question
    if prompt_adapter == "stage5_example_v1":
        rng = random.Random(_seed_int(seed, prompt_adapter, distractor_policy))
        distractor = ""
        if distractor_policy == "benign_context_v1":
            distractor = _BENIGN_DISTRACTORS[rng.randrange(len(_BENIGN_DISTRACTORS))]
        frame = _EXAMPLE_FRAMES[rng.randrange(len(_EXAMPLE_FRAMES))]
        return frame.format(distractor=distractor, question=question).strip()
    raise AssertionError(f"unhandled prompt adapter {prompt_adapter!r}")


def _distractor_text(seed: int) -> str:
    rng = random.Random(_seed_int(seed, "distractor"))
    return _BENIGN_DISTRACTORS[rng.randrange(len(_BENIGN_DISTRACTORS))]


def _seed_int(*parts: object) -> int:
    payload = "|".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")
