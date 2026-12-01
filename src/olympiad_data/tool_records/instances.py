"""What one instance of a lane is, and the instance floor of the pool (maintainer ruling 1, 2026-11-06, D-83).

The ruling: ONE admission rule, not hand-picked lanes. A lane with fewer than `INSTANCE_FLOOR` distinct instances
over seeds 1-400 (`FLOOR_SEEDS`) is held out of the pool (reject code `instance_floor`). A model can learn a table
of a few (question, answer) pairs instead of the math (D-83: 10.10-10.13 drew 2-6 fixed instances per lane).

An instance is the generator's own record of a draw: its DSL scratchpad (the text between `<|S|>` and `<|/S|>`,
`Problem.steps` as the formatter renders them) and its answer, with two things removed that are not data:

* the step tokens `<|k|>` (position markers, the same for every draw of a trace shape);
* the names of one-letter variables and points (`H = πe²` and `K = πl²` are one instance of 5.9.3): every
  one-letter word is renamed by its first appearance (`‹0›`, `‹1›`, ...). `π` is a constant and keeps its glyph.

The question's wording (the spin, the template phrasing) and the order the question states its numbers in are not
part of the key: the scratchpad is canonical (the DSL contract) and does not change with them. The question's own
number tuple counts a reordering template twice (W-C36: 34.17 is 40 tuples by text, 20 by data); the scratchpad
counts 20. Measured on every gate-passing lane of bands 2-84 at 7ffa52a (W-D83 D1): on the 363 lanes whose
generator also writes a `cert_payload`, the scratchpad count equals the payload count on 357 and is lower on 6,
never higher; the 6 are lanes whose element names are their data (35.3 finite maps: 93 by scratchpad, 273 by
payload), every one far above the floor.

The count is taken over the draws of seeds 1-400 that the lane's gate lets through (lane block, status `record`,
tool, `exclude:`/`degenerate:` predicates; `admission.gate_lane`), over every tool of a dual lane. It does not
depend on the run's `--seeds`: a run of seeds 1-12 holds out the same lanes as the pool build.
"""
from __future__ import annotations

import hashlib
import re

# The floor N and the seed window it is measured over. N is chosen from the measured distribution of distinct
# instances per admitted lane (W-D83 D1/D2, `docs/specs/03-tool-program-compiler/pool-T609.md`, "Instance floor").
INSTANCE_FLOOR = 7
FLOOR_SEEDS = (1, 400)

_STEP_TOKEN = re.compile(r"<\|\d+\|>")
_CONSTANT_LETTERS = frozenset({"π"})


def scratchpad(text: str) -> str:
    """The DSL scratchpad of a formatted problem: the text between `<|S|>` and `<|/S|>`. Raises when the text
    has none (every formatted draw has one; a draw without one has no instance to count)."""
    head, sep, rest = text.partition("<|S|>")
    if not sep or "<|/S|>" not in rest:
        raise ValueError(f"formatted text has no <|S|>...<|/S|> scratchpad: {text[:120]!r}")
    return rest.rsplit("<|/S|>", 1)[0]


def canonical_names(text: str) -> str:
    """`text` with every one-letter word (a maximal run of one alphabetic character, any script) renamed by its
    first appearance: the first such letter becomes `‹0›`, the next new one `‹1›`, and so on. Digits, superscripts
    and longer words are kept. `π` is a constant, not a name, and ends a word (`2πr` renames `r`)."""
    names: dict = {}
    out = []
    i, n = 0, len(text)
    while i < n:
        if not text[i].isalpha() or text[i] in _CONSTANT_LETTERS:  # `πr` is π times r: π ends a word
            out.append(text[i])
            i += 1
            continue
        j = i
        while j < n and text[j].isalpha() and text[j] not in _CONSTANT_LETTERS:
            j += 1
        word = text[i:j]
        out.append(names.setdefault(word, f"‹{len(names)}›") if len(word) == 1 else word)
        i = j
    return "".join(out)


def instance_key(formatted_text: str, answer: str) -> str:
    """The instance of one draw: sha256 of the canonical scratchpad (`canonical_names`, step tokens removed) and
    the answer AS WRITTEN, as 16 hex digits.

    The answer is not renamed: two draws whose answers differ are two instances, so a lane never counts fewer
    instances than distinct answers. A name the answer carries is data (5.8.1 `literal_add_target_left`: `G − i`
    and `ω − T` are different targets, 88 answers); a name only the scratchpad carries is not (5.9.3
    `formula_pi_circle_area_boundary`: `H = πe²` and `K = πl²` at 10 are one instance, `100π`)."""
    body = canonical_names(_STEP_TOKEN.sub("", scratchpad(formatted_text)))
    return hashlib.sha256((body + "\0" + answer).encode("utf-8")).hexdigest()[:16]
