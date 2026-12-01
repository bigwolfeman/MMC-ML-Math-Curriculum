"""Read a rendered derivation chain back one link at a time.

The one-operation-per-``=`` contract (77.6, 80.7, 83.1, 83.2) is checked the
same way everywhere: split the chain on ``=``, evaluate every link as an exact
Fraction in trace notation, require every link to equal the value the chain
claims and every link to differ from its neighbour. A fused step and a
restated step both fail. The gate tests for those stages share this module so
the reader cannot drift between them.
"""
from __future__ import annotations

import base64
import json
import random
import re
from fractions import Fraction

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

MINUS = "−"
_INT = re.compile(r"\d+")
_SUP2 = "²"


def gen(stage: str):
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])


def draw(stage: str, seed: int):
    """(problem, decoded cert payload, trace line contents) for one seeded draw."""
    problem = gen(stage).generate(_rng=random.Random(seed))
    data = json.loads(base64.urlsafe_b64decode(problem.cert_payload[4:]))
    return problem, data, [step.content for step in problem.steps]


def rat(payload) -> Fraction:
    """Payload rational: ``[num, den]`` pair or bare int."""
    return Fraction(*payload) if isinstance(payload, list) else Fraction(payload)


def value(link: str) -> Fraction:
    """Exact value of one chain link written in trace notation."""
    text = link.replace(MINUS, "-").replace("·", "*").replace(_SUP2, "**2")
    text = _INT.sub(lambda m: f"F({m.group(0)})", text)
    return eval(text, {"__builtins__": {}}, {"F": Fraction})  # noqa: S307 trace notation only


def links(chain: str) -> list[str]:
    return chain.split("=")


def one_op_per_link(chain: str, expected: Fraction) -> list[str]:
    parts = links(chain)
    values = [value(link) for link in parts]
    assert all(v == expected for v in values), (chain, values)
    assert all(a != b for a, b in zip(parts, parts[1:])), ("a link restates its neighbour", chain)
    return parts


def line(lines, prefix: str) -> str:
    """The single trace line starting with ``prefix``, with the prefix removed."""
    hits = [text for text in lines if text.startswith(prefix)]
    assert len(hits) == 1, (prefix, lines)
    return hits[0][len(prefix):]
