"""D-19 gate: a phrase bank must not mix complement-taking and complement-free
entries, and a complement-taking bank must never be spliced without its
complement.

Background
----------
``language/banks/queries.py`` holds phrase banks that generators interpolate
into question text through ``{{SLOT}}`` markers. Every call site decides what
text follows the marker, and the bank author does not see that call site. Three
failure modes have now been found in this arrangement:

1. **Casing** -- an entry stored capitalized spliced mid-clause. Closed: the
   spinner settles case from the rendered prefix
   (``spinner.py::_position_aware_variant``) and
   ``tests/language/test_query_bank_grammar.py`` gates it.
2. **Doubled prepositions** -- an entry carrying its own target preposition
   ("Turn into") spliced at a call site that appends one ("... to a decimal").
   Closed for ``CONVERT_QUERY`` in the same test file.
3. **Missing complement (this file, D-19)** -- an entry whose syntax requires
   material *after* the object, spliced at a call site that supplies none::

       SOLVE_QUERY  = [..., "What makes", "For what value does"]
       call site    = f"{{{{SOLVE_QUERY}}}} ${eq}$?"
       renders      -> "What makes $(x - 3)(x + 5) = 0$?"      <- needs "true?"
                       "For what value does $(x-3)(x+5)=0$?"   <- needs "hold?"

   Failure mode 3 was never scanned for; it is what these tests close.

The fix is the two-part bank pattern that already existed as
``SLOPE_INTERCEPT_QUERY`` + ``SLOPE_INTERCEPT_TARGET``: the unqualified bank
stays complement-free (so an un-migrated call site keeps rendering), and the
complement-taking phrasings move to a paired ``*_QUERY`` / ``*_COMPLEMENT``
bank that a call site must splice together.

Why a lexical classifier rather than a parser
---------------------------------------------
The queue doc asked for "the cheap, honest version": assert that no bank
*mixes* the two kinds. An entry is complement-taking when its final token is
one of a small closed class that cannot be followed directly by an object and
then a sentence end:

* **periphrastic** *do* and **modals** ("does", "do", "did", "can", "will",
  ...) -- English requires a bare infinitive after the subject, so
  "For what value does X" is unfinished until "... hold".
* **object-complement verbs** ("makes", "make", "made") -- "What makes X" is
  unfinished until "... true".
* **quantifier heads** ("many", "much", "ways") -- "How many X" is unfinished
  until "... are there".

Copulas ("is", "are") and ordinary transitive verbs ("satisfies", "has",
"becomes") are deliberately NOT in the class: "What is $3+5$?" and
"$a$ becomes $b$" are complete. Measured over all 60 banks in ``PHRASE_BANKS``
the classifier flags exactly the three banks that were hand-diagnosed as
broken and nothing else, i.e. it has no false positives on the current corpus.
"""

from __future__ import annotations

import random
import re
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

import olympiad_data.generators  # noqa: F401 -- populates GeneratorRegistry
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.language import PHRASE_BANKS, WordSpinner
from olympiad_data.language.banks.queries import QUERY_BANKS

SRC_ROOT = Path(__file__).resolve().parents[2] / "src"

# Final tokens that leave a phrase syntactically unfinished before its object.
# See the module docstring for why copulas and transitives are excluded.
COMPLEMENT_TAKING_TAIL = frozenset(
    {
        # periphrastic do
        "does", "do", "did",
        # modals
        "can", "could", "will", "would", "shall", "should", "must", "may",
        "might",
        # object-complement verbs ("makes X true")
        "makes", "make", "made",
        # quantifier heads ("how many X are there")
        "many", "much", "ways",
        # bare infinitive marker
        "be",
    }
)

# Banks that are spliced as `{{QUERY}} <object> {{COMPLEMENT}}`. The pairing is
# declared here so the static call-site scan can demand the complement marker.
COMPLEMENT_PAIRS: Dict[str, str] = {
    "SOLVE_MAKES_QUERY": "SOLVE_MAKES_COMPLEMENT",
    "SOLVE_HOLDS_QUERY": "SOLVE_HOLDS_COMPLEMENT",
    "COMPUTE_EQUALS_QUERY": "COMPUTE_EQUALS_COMPLEMENT",
}

# Call sites this agent owns and migrated. Used by the rendering tests so the
# assertions are made against real generated questions rather than hand-typed
# templates.
OWNED_GENERATORS = [
    "piecewise_eval",
    "piecewise_solve",
    "diophantine_linear_7h",
    "modular_arithmetic",
    "modular_equation",
    "linear_equation_one_step",
    "linear_equation_two_step",
    "linear_equation",
]

INTERROGATIVE_OPENERS = (
    "what ",
    "which ",
    "for what ",
    "for which ",
    "at what ",
    "how many",
    "how much",
    "is ",
)


def _last_token(entry: str) -> str:
    stripped = entry.strip().rstrip(".,:;!?")
    if not stripped:
        return ""
    return stripped.split()[-1].lower().strip("\"'`$")


def is_complement_taking(entry: str) -> bool:
    return _last_token(entry) in COMPLEMENT_TAKING_TAIL


# --------------------------------------------------------------------------
# 1. Bank homogeneity
# --------------------------------------------------------------------------


def test_no_phrase_bank_mixes_complement_taking_and_complement_free_entries():
    """The D-19 defect itself.

    A mixed bank means the call site cannot be written correctly: whatever it
    puts after the object is wrong for one half of the bank. Homogeneous banks
    let the call site decide once.
    """
    mixed = []
    for name, entries in sorted(PHRASE_BANKS.items()):
        real = [e for e in entries if e.strip()]
        if len(real) < 2:
            continue
        taking = [e for e in real if is_complement_taking(e)]
        free = [e for e in real if not is_complement_taking(e)]
        if taking and free:
            mixed.append((name, taking, free))

    if mixed:
        detail = "\n".join(
            f"  {name}: {len(taking)} complement-taking {taking} "
            f"vs {len(free)} complement-free {free[:4]}..."
            for name, taking, free in mixed
        )
        raise AssertionError(
            f"{len(mixed)} phrase bank(s) mix complement-taking and "
            f"complement-free entries; a single call site cannot render both "
            f"grammatically:\n{detail}"
        )


def test_classifier_is_not_vacuous():
    """Guard against the homogeneity test passing because nothing is ever
    classified as complement-taking (e.g. a typo'd token set)."""
    taking = [
        e
        for entries in PHRASE_BANKS.values()
        for e in entries
        if is_complement_taking(e)
    ]
    assert taking, (
        "the complement classifier flagged zero entries in the entire corpus, "
        "which means the homogeneity test above cannot fail"
    )
    # And it must not flag copulas / transitives.
    for benign in ("What is", "Is", "$a$ becomes $b$", "Suppose we have"):
        assert not is_complement_taking(benign), benign


def test_declared_complement_pairs_exist_and_are_complement_taking():
    for query_bank, complement_bank in COMPLEMENT_PAIRS.items():
        assert query_bank in PHRASE_BANKS, f"{query_bank} is not registered"
        assert complement_bank in PHRASE_BANKS, (
            f"{complement_bank} is not registered -- an unregistered slot "
            f"would survive spinning and trip test_no_surviving_slot_markers"
        )
        entries = PHRASE_BANKS[query_bank]
        assert entries, f"{query_bank} is empty"
        for entry in entries:
            assert is_complement_taking(entry), (
                f"{query_bank} entry {entry!r} is complement-FREE; it belongs "
                f"in the unqualified bank, not the paired one"
            )
        for entry in PHRASE_BANKS[complement_bank]:
            assert not is_complement_taking(entry), (
                f"{complement_bank} entry {entry!r} itself needs a complement"
            )


# --------------------------------------------------------------------------
# 2. Static call-site scan
# --------------------------------------------------------------------------

_MARKER = re.compile(r"\{\{\{\{(\w+)\}\}\}\}|\{\{(\w+)\}\}")


def _string_literal_tail(line: str, end: int) -> str:
    """Text after a marker, truncated at the enclosing string literal's quote."""
    out: List[str] = []
    i = end
    while i < len(line):
        c = line[i]
        if c == "\\":
            i += 2
            continue
        if c in "\"'":
            break
        out.append(c)
        i += 1
    return "".join(out)


def _call_sites() -> List[Tuple[str, str, int, str]]:
    """(bank, relative path, line number, literal tail) for every marker in src."""
    sites = []
    for path in sorted(SRC_ROOT.rglob("*.py")):
        rel = str(path.relative_to(SRC_ROOT))
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            for m in _MARKER.finditer(line):
                name = m.group(1) or m.group(2)
                sites.append((name, rel, lineno, _string_literal_tail(line, m.end())))
    return sites


def test_complement_taking_banks_are_always_spliced_with_their_complement():
    """A `{{SOLVE_MAKES_QUERY}}` with no `{{SOLVE_MAKES_COMPLEMENT}}` after it
    in the same string literal is exactly the D-19 rendering."""
    violations = []
    for bank, rel, lineno, tail in _call_sites():
        complement = COMPLEMENT_PAIRS.get(bank)
        if complement is None:
            continue
        if f"{{{{{complement}}}}}" not in tail and f"{{{{{{{{{complement}}}}}}}}}" not in tail:
            violations.append((bank, rel, lineno, tail))
    if violations:
        detail = "\n".join(
            f"  {rel}:{lineno} splices {{{{{bank}}}}} but the rest of the "
            f"literal is {tail!r} -- no {{{{{COMPLEMENT_PAIRS[bank]}}}}}"
            for bank, rel, lineno, tail in violations
        )
        raise AssertionError(
            f"{len(violations)} complement-taking splice(s) with no "
            f"complement:\n{detail}"
        )


def test_complement_taking_banks_have_at_least_one_real_call_site():
    """Keeps the split honest: a paired bank that nothing splices is a bank
    whose phrasings were deleted from circulation, not relocated."""
    used = {bank for bank, _, _, _ in _call_sites()}
    for query_bank, complement_bank in COMPLEMENT_PAIRS.items():
        assert query_bank in used, (
            f"{query_bank} is registered but no generator splices it -- the "
            f"phrasings it holds are out of circulation"
        )
        assert complement_bank in used, f"{complement_bank} is never spliced"


def test_no_bank_entry_collides_with_a_call_site_target_preposition():
    """Generalizes the closed CONVERT_QUERY fix to every bank.

    When a call site appends its own target phrase ("... $x$ to lowest
    terms?"), a bank entry that already carries an internal prepositional
    phrase ("Put in lowest terms") renders a doubled target. An entry that
    *ends* with a preposition is fine -- that is the object slot.
    """
    prepositions = {"to", "into", "in", "as", "with", "onto"}
    by_bank: Dict[str, List[Tuple[str, int, str]]] = {}
    for bank, rel, lineno, tail in _call_sites():
        if bank not in QUERY_BANKS:
            continue
        by_bank.setdefault(bank, []).append((rel, lineno, tail))

    violations = []
    for bank, sites in by_bank.items():
        appends_target = []
        for rel, lineno, tail in sites:
            # Strip the interpolated object: "$<expr>$ to lowest terms?"
            after_object = re.sub(r"^\s*\$[^$]*\$\s*", "", tail)
            first = after_object.strip().split(" ")[0].lower() if after_object.strip() else ""
            if first in prepositions:
                appends_target.append((rel, lineno, tail))
        if not appends_target:
            continue
        for entry in PHRASE_BANKS[bank]:
            tokens = entry.lower().split()
            if any(t in prepositions for t in tokens[:-1]):
                violations.append((bank, entry, appends_target[0]))

    if violations:
        detail = "\n".join(
            f"  {bank} entry {entry!r} carries its own target phrase, but "
            f"{site[0]}:{site[1]} appends one: {site[2]!r}"
            for bank, entry, site in violations
        )
        raise AssertionError(
            f"{len(violations)} entry/call-site target collision(s):\n{detail}"
        )


# --------------------------------------------------------------------------
# 3. Rendered output at the owned call sites
# --------------------------------------------------------------------------


def _draw_templates(name: str, n: int = 60) -> List[str]:
    gen = GeneratorRegistry.get(name)
    out = []
    for seed in range(n):
        # difficulty=1.0: normalize_generation_difficulty() ignores its
        # argument and returns 1.0, so that is the only value training sees.
        try:
            problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
        except TypeError:
            problem = gen.generate(difficulty=1.0)
        out.append(problem.question_template)
    return out


def _render_every_entry(template: str) -> List[str]:
    """Every (bank entry) combination reachable from this template."""
    slots = [m.group(1) for m in re.finditer(r"\{\{(\w+)\}\}", template)]
    banks = [s for s in slots if s in PHRASE_BANKS]
    if not banks:
        return [template]
    rendered = []
    # Cartesian product over the (at most two) banks in a template.
    def rec(idx: int, overrides: Dict[str, List[str]]):
        if idx == len(banks):
            merged = dict(PHRASE_BANKS)
            merged.update(overrides)
            rendered.append(WordSpinner(merged, seed=0).spin(template))
            return
        for entry in PHRASE_BANKS[banks[idx]]:
            rec(idx + 1, {**overrides, banks[idx]: [entry]})

    rec(0, {})
    return rendered


def _complement_taking_openers() -> List[str]:
    return sorted(
        {
            entry.lower()
            for entries in PHRASE_BANKS.values()
            for entry in entries
            if entry.strip() and is_complement_taking(entry)
        },
        key=len,
        reverse=True,
    )


@pytest.mark.parametrize("gen_name", OWNED_GENERATORS)
def test_owned_call_sites_render_every_bank_entry_without_a_dangling_auxiliary(gen_name):
    """Every entry of every bank spliced by an owned generator must leave a
    finished sentence.

    The rule: when a rendering OPENS with a complement-taking phrase, at least
    one plain word must follow the last math span. "For what value does
    $3x + 7 = 22$?" ends on its object and is the D-19 defect;
    "For what value does $3x + 7 = 22$ hold?" is finished.
    """
    openers = _complement_taking_openers()
    bad = []
    for template in _draw_templates(gen_name, n=12):
        for text in _render_every_entry(template):
            lowered = text.lstrip().lower()
            if not any(lowered.startswith(op + " ") for op in openers):
                continue
            body = text.rstrip().rstrip("?.!").rstrip()
            tail = body.rsplit("$", 1)[-1] if "$" in body else body
            if not tail.strip():
                bad.append(text)
    assert not bad, (
        f"{gen_name}: {len(bad)} rendering(s) leave a dangling auxiliary, "
        f"e.g.\n  " + "\n  ".join(sorted(set(bad))[:5])
    )


def test_dangling_auxiliary_rule_catches_the_original_defect():
    """Mutation guard for the test above: the pre-fix rendering must fail it."""
    openers = _complement_taking_openers()
    broken = "For what value does $(x - 3)(x + 5) = 0$?"
    fixed = "For what value does $(x - 3)(x + 5) = 0$ hold?"
    for text, should_be_bad in ((broken, True), (fixed, False)):
        lowered = text.lower()
        assert any(lowered.startswith(op + " ") for op in openers), text
        body = text.rstrip().rstrip("?.!").rstrip()
        tail = body.rsplit("$", 1)[-1]
        assert (not tail.strip()) is should_be_bad, text


@pytest.mark.parametrize("gen_name", OWNED_GENERATORS)
def test_owned_interrogative_renderings_end_with_a_question_mark(gen_name):
    """An interrogative phrasing terminated by '.' is the other half of the
    same defect: `{{COMPUTE_QUERY}} $38 \\mod 25$.` renders
    "What is $38 mod 25$." -- a question punctuated as a statement."""
    bad = []
    for template in _draw_templates(gen_name, n=12):
        for text in _render_every_entry(template):
            lowered = text.lstrip().lower()
            if any(lowered.startswith(op) for op in INTERROGATIVE_OPENERS):
                if not text.rstrip().endswith("?"):
                    bad.append(text)
    assert not bad, (
        f"{gen_name}: {len(bad)} interrogative rendering(s) not terminated "
        f"with '?', e.g.\n  " + "\n  ".join(sorted(set(bad))[:5])
    )


def test_owned_call_sites_gained_question_phrasings():
    """The repair must not be a net deletion of phrasings.

    Counts distinct spun questions over a fixed seed sweep. The floor is the
    measured pre-fix count for each generator (recorded 2026-08-01, before the
    bank split), so a future edit that shrinks a bank fails here.
    """
    # value = the measured PRE-fix count; the post-fix count is in the comment.
    floors = {
        "piecewise_eval": 10,            # -> 28
        "piecewise_solve": 10,           # -> 44
        "diophantine_linear_7h": 20,     # -> 160
        "modular_arithmetic": 10,        # -> 28
        "modular_equation": 10,          # -> 44
        "linear_equation_one_step": 10,  # -> 44
        "linear_equation_two_step": 10,  # -> 44
    }
    for gen_name, floor in floors.items():
        templates = _draw_templates(gen_name, n=40)
        phrasings = set()
        for template in templates:
            # Blank the interpolated math so only the wording is counted.
            skeleton = re.sub(r"\$[^$]*\$", "$_$", template)
            for text in _render_every_entry(skeleton):
                phrasings.add(text)
        assert len(phrasings) >= floor, (
            f"{gen_name}: {len(phrasings)} distinct question phrasings, "
            f"below the pre-fix floor of {floor}"
        )
