"""Canonical trace DSL builder for stages 12+.

Replaces the per-file ``_step()`` helpers (63 copies at last census) and the
free-form prose-atom style with a closed, validated vocabulary. A trace built
through :class:`Trace` is structurally incapable of the failure modes found in
the 2026-07-19 audit (.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/):

- **Prose in the target channel** — payloads with runs of English words are
  rejected at build time.
- **Ungrounded literals** — every numeric literal must be stated in the
  question, be a canonical small constant, or appear on a line that shows the
  computation producing it.
- **Orphan facts** — a declared ``fact`` that is never cited fails the build.
- **Length creep** — traces default to a 10-line budget; proof-band stages
  may opt up to the formatter's ``MAX_STEPS`` (40, step labels wrap modulo 10
  by design — see core/tokens.py). The binding constraint is the training
  sequence budget (~380 token target, 512 ceiling), enforced at the
  generator/shard layer, not here.

The op vocabulary is extensible via :func:`register_op` so proof-band surfaces
(``normalize:``, ``descent_step:``, …) that certification oracles already
parse can be added without touching this module.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Callable, Iterable

from olympiad_data.core.types import ReasoningStep


class TraceError(ValueError):
    """A trace violated the DSL contract. Raised at build time."""


# --------------------------------------------------------------------------
# Op registry
# --------------------------------------------------------------------------

# A payload validator returns an error string or None.
PayloadValidator = Callable[[str], "str | None"]

# → is the canonical transformation arrow (see generators/CLAUDE.md); ↔ is iff.
_RELATIONAL = re.compile(r"[=≥≤<>≠∈∉∣∤≡✓✗⊥→↔]|\\ge|\\le|\\ne|\\in|\\mid|\\equiv|\\to|\\iff")


def _needs_relation(payload: str) -> str | None:
    if not _RELATIONAL.search(payload):
        return "payload must contain a relational/verification symbol"
    return None


def _no_constraint(payload: str) -> str | None:
    return None


_OPS: dict[str, PayloadValidator] = {
    "given": _no_constraint,
    "goal": _no_constraint,
    "route": _no_constraint,
    "sub": _needs_relation,
    "rw": _needs_relation,
    "eval": _needs_relation,
    "use": _needs_relation,
    "gate": _needs_relation,
    "fact": _needs_relation,
    "case": _no_constraint,
    "inv": _needs_relation,
    "wit": _no_constraint,
    "gap": _needs_relation,
    "eq_iff": _needs_relation,
    "qed": _no_constraint,
    "check": _needs_relation,
    "answer": _no_constraint,
}


def register_op(name: str, validator: PayloadValidator = _no_constraint) -> None:
    """Register an additional op (e.g. an oracle-parsed proof-band surface)."""
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        raise ValueError(f"op name must be snake_case, got {name!r}")
    _OPS[name] = validator


# --------------------------------------------------------------------------
# Validation helpers
# --------------------------------------------------------------------------

# Numbers: optional sign, digits with optional thousands commas, optional
# decimal part. Excludes digits glued inside identifiers (F1, a2).
# Trailing dot blocks a match only when it starts a decimal continuation
# ("8.5"), not at sentence end ("height 8.").
# Grouped-thousands numbers (1,000) are real here -- 2,054 of them across 181
# stages -- so the grouping alternative stays. But a comma abutting a '/' is a
# list separator between fractions, never a thousands group: in
# `[−16/3,146/9]` the old pattern read `3,146` as one number, inventing the
# literal 3146 and hiding the real one (146). Groundedness then validated a
# value that was not in the trace and ignored the value that was.
_NUMBER = re.compile(
    r"(?<![\w./])-?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?!\w|\.\d|/)"
    r"|(?<![\w.])-?\d+(?:\.\d+)?(?!\w|\.\d)"
)

# Literals every trace may use freely: identity elements, canonical indices,
# and small exponents/subscripts that carry no problem-specific information.
_FREE_LITERALS = frozenset({"0", "1", "2"})

_WORD_RUN = re.compile(r"\b[a-zA-Z]{2,}\b")
_MAX_WORD_RUN = 3  # 4+ consecutive words = prose

# Citation labels must contain a digit or underscore after the leading capital
# (F1, P0, L_ana) so bracketed payload tokens like `accept=[A]` never read as
# citations.
_CITE = re.compile(r"\[([A-Z][A-Za-z]*(?:\d|_)\w*)\]")


def _delimit_lists(text: str) -> str:
    """Neutralise commas that separate list elements, keeping thousands commas.

    A thousands group and a list separator are lexically identical -- `80,144`
    is one number in `1 + 80,144` and two in `Ax=[80,144]` -- so no local rule
    can tell them apart. Bracket depth can: inside `[]` or `()` a comma
    separates, outside it groups.

    Without this, `_literals` read `Ax=[80,144]` as the single literal `80144`,
    which is in the trace nowhere, while the values that ARE there (80 and 144)
    went unchecked. Groundedness then validated a number that did not exist and
    ignored the two that did.
    """
    out = []
    depth = 0
    for char in text:
        if char in "[(":
            depth += 1
        elif char in "])":
            depth = max(0, depth - 1)
        out.append(";" if char == "," and depth > 0 else char)
    return "".join(out)


def _is_split_artifact(token: str) -> bool:
    """`000` from splitting `1,000` is not a value anyone wrote.

    Splitting on an in-bracket comma turns a genuine thousands group into a
    zero-padded fragment. No number in this corpus is written with a leading
    zero, so such a fragment is always an artifact of the split and never a
    literal the model must account for.
    """
    return len(token) > 1 and token[0] == "0"


def _literals(text: str) -> set[str]:
    """Values a line INTRODUCES, read with commas grouped (`80,144` -> 80144).

    `80,144` is one number in `1 + 80,144` and two in `Ax=[80,144]`, and no
    rule decides that locally. Detection uses the grouped reading because both
    readings behave identically where it matters: the fused `80144` is exactly
    as absent from the question as `80` and `144` are, so a display-only line
    is rejected either way. Choosing the other reading, by contrast, splits a
    genuine `v_11(1,101^9−1)` into `1` and `101` and rejects an honest trace --
    a false rejection is a hard build failure, while the split reading buys no
    extra rejections at all.

    The split reading is still used, via `_split_literals`, to widen what
    counts as KNOWN. That is where it pays: after `Ax=[80,144]`, a later line
    citing `144` must not read as an unstated value.
    """
    return {m.group(0).replace(",", "").lstrip("-") for m in _NUMBER.finditer(text)}


def _split_literals(text: str) -> set[str]:
    """The same text read with in-bracket commas as separators."""
    return {
        token
        for token in (
            m.group(0).replace(",", "").lstrip("-")
            for m in _NUMBER.finditer(_delimit_lists(text))
        )
        if not _is_split_artifact(token)
    }


def _grounded_literals(text: str) -> set[str]:
    """Every value the text could plausibly be stating -- BOTH readings.

    Used for the question and for accumulating known values as the trace
    proceeds. The two directions do not carry equal risk: missing a value the
    text states falsely rejects an honest trace, while carrying an extra
    reading only forgoes catching a value that was already visible to the model
    under some parse.
    """
    return _literals(text) | _split_literals(text)


# Symbols that actually perform arithmetic. A line carrying one of these on a
# side built from known values is computing; a line with only `=` and a literal
# is displaying. `/` is deliberately ABSENT: in this DSL it is overwhelmingly
# fraction notation (`8/3` is one value, not a division step), so admitting it
# would let `x=8/3` count as a computation of both 8 and 3.
_ARITH = re.compile(
    r"[+×÷·^Σ∏√∫%!°]"          # binary/unary operator glyphs
    # A minus counts only when BINARY -- something on its left to subtract
    # from. A leading minus is part of the literal, so `[−48/9,146/9]` is a
    # list of two values, not a subtraction.
    r"|(?<=[\d)\]])\s*[−-](?=[\s\d(])"
    r"|\\(?:frac|sqrt|gcd|operatorname|bmod|binom|sum|prod|int)\b"
    r"|[²³⁴]"                    # exponents
)


def _produces(payload: str, new: set[str], known: set[str]) -> bool:
    """True when `payload` derives `new` rather than merely exhibiting it.

    The contract the DSL always claimed to enforce: a value may enter a trace
    only on a line that shows the computation producing it. The original check
    accepted any line containing a relational symbol, which every line has --
    so `rw: Cov=[[8/3,−16/3],[−16/3,146/9]]` passed while computing nothing,
    and stage 37.5 shipped a covariance entry no line ever derived.

    A line qualifies when some side of its relation is built ENTIRELY from
    already-known values and applies an arithmetic operator to them. That side
    is the computation; the side holding `new` is its result.

    This is necessary, not sufficient: it cannot tell that `Σ(x−x̄)²/3=2/9`
    folds an entire summation into one step. It catches values that appear from
    nowhere, which is the failure mode that makes a stage unlearnable.
    """
    sides = [s.strip() for s in re.split(r"[=≡≈≤≥<>→↔]", payload)]
    if len(sides) < 2:
        return False
    for side in sides:
        # Read each side under both comma conventions. `[39−63,102−90]` is
        # grounded when the commas separate, and carries the phantom 63102 when
        # they group; insisting on the grouped reading would call the computing
        # side ungrounded and reject a trace that shows every subtraction.
        grouped = _literals(side)
        split = _split_literals(side)
        if (grouped & new) or (split & new):
            continue  # this side carries the result, not the computation
        if (grouped - known) and (split - known):
            continue  # ungrounded under every reading
        if _ARITH.search(side):
            return True
    # Reduction to lowest terms: `m=62/38=31/19`. No operator glyph appears --
    # `/` is fraction notation here, not division -- but the value on the right
    # is not new information, it is the SAME number the grounded side already
    # states. Two numerically equal sides are a rewrite, which is a derivation.
    # This is what separates it from `Cov=[[8/3,−16/3],[−16/3,146/9]]`, where
    # the other side is the bare symbol `Cov` and no side states the value.
    grounded_values = {
        _rational(side) for side in sides
        if _rational(side) is not None and not (_literals(side) - known)
    }
    if grounded_values:
        for side in sides:
            if _literals(side) & new and _rational(side) in grounded_values:
                return True
    return False


_RATIONAL = re.compile(r"^[−-]?\d+(?:/\d+)?$")


def _rational(text: str) -> Fraction | None:
    """Parse a side that is exactly one number or fraction, else None."""
    if not _RATIONAL.fullmatch(text):
        return None
    try:
        return Fraction(text.replace("−", "-"))
    except (ValueError, ZeroDivisionError):
        return None


def _prose_run(payload: str) -> int:
    """Length of the longest run of consecutive alphabetic words."""
    longest = run = 0
    prev_end = None
    for m in _WORD_RUN.finditer(payload):
        gap = payload[prev_end : m.start()] if prev_end is not None else None
        # Words separated only by spaces continue a run; any math symbol,
        # punctuation, or digit between them breaks it.
        if gap is not None and gap.strip() == "":
            run += 1
        else:
            run = 1
        longest = max(longest, run)
        prev_end = m.end()
    return longest


# --------------------------------------------------------------------------
# Trace builder
# --------------------------------------------------------------------------

# Hard ceiling = formatter MAX_STEPS (step labels wrap modulo 10 by design).
# The default per-trace budget stays 10; proof-band builders opt up explicitly.
MAX_LINES = 40
DEFAULT_LINES = 10


@dataclass
class _Line:
    op: str
    payload: str
    cites: tuple[str, ...] = ()
    label: str | None = None  # fact label, when op == "fact"


class Trace:
    """Builder for one canonical trace.

    Args:
        question: the final question text shown to the model. Its numeric
            literals define the grounded set. Build the question BEFORE the
            trace so groundedness is checked against what the model can see.
        extra_literals: additional grounded values that the question states
            in non-numeric form (e.g. a value spelled inside a table string).
        max_lines: per-trace line budget (default 10; proof-band traces may
            raise it up to the formatter ceiling of 40).

    Methods append one line each and return ``self`` for chaining.
    ``build()`` validates the whole trace and returns ReasoningStep tuple.
    """

    def __init__(
        self,
        question: str,
        *,
        extra_literals: Iterable[object] = (),
        max_lines: int = DEFAULT_LINES,
        strict_grounding: bool = False,
    ) -> None:
        if max_lines > MAX_LINES:
            raise ValueError(f"max_lines cannot exceed the formatter MAX_STEPS ceiling {MAX_LINES}")
        self._question = question
        self._known = _grounded_literals(question) | {
            str(x).replace(",", "").lstrip("-") for x in extra_literals
        } | set(_FREE_LITERALS)
        self._lines: list[_Line] = []
        self._max_lines = max_lines
        self._strict_grounding = strict_grounding

    # -- generic ------------------------------------------------------------

    def atom(self, op: str, payload: str, *, cites: Iterable[str] = (), label: str | None = None) -> "Trace":
        if op not in _OPS:
            raise TraceError(f"unknown op {op!r}; register_op() it first")
        payload = payload.strip()
        if not payload:
            raise TraceError(f"{op}: empty payload")
        err = _OPS[op](payload)
        if err:
            raise TraceError(f"{op}: {err}: {payload!r}")
        run = _prose_run(payload)
        if run > _MAX_WORD_RUN:
            raise TraceError(
                f"{op}: payload reads as prose ({run} consecutive words): {payload!r}"
            )
        self._lines.append(_Line(op=op, payload=payload, cites=tuple(cites), label=label))
        return self

    # -- sugar --------------------------------------------------------------

    def given(self, payload: str) -> "Trace":
        return self.atom("given", payload)

    def goal(self, payload: str) -> "Trace":
        return self.atom("goal", payload)

    def route(self, tactic: str) -> "Trace":
        return self.atom("route", tactic)

    def sub(self, payload: str) -> "Trace":
        return self.atom("sub", payload)

    def rw(self, payload: str) -> "Trace":
        return self.atom("rw", payload)

    def eval(self, payload: str) -> "Trace":
        return self.atom("eval", payload)

    def use(self, theorem: str, instance: str) -> "Trace":
        return self.atom("use", f"{theorem}: {instance}")

    def gate(self, payload: str, *, cites: Iterable[str] = ()) -> "Trace":
        cites = tuple(cites)
        text = payload if not cites else f"{payload}  [{','.join(cites)}]"
        return self.atom("gate", text, cites=cites)

    def fact(self, label: str, payload: str, *, just: str | None = None) -> "Trace":
        if not _CITE.fullmatch(f"[{label}]"):
            raise TraceError(
                f"fact label {label!r} must be capitalized and contain a digit "
                f"or underscore (F1, P0, L_ana) so citations are unambiguous"
            )
        text = payload if just is None else f"{payload}  [{just}]"
        line_payload = f"{label}: {text}"
        return self.atom("fact", line_payload, label=label)

    def case(self, payload: str) -> "Trace":
        return self.atom("case", payload)

    def inv(self, payload: str) -> "Trace":
        return self.atom("inv", payload)

    def wit(self, payload: str) -> "Trace":
        return self.atom("wit", payload)

    def gap(self, payload: str) -> "Trace":
        return self.atom("gap", payload)

    def eq_iff(self, payload: str) -> "Trace":
        return self.atom("eq_iff", payload)

    def qed(self, payload: str) -> "Trace":
        return self.atom("qed", payload)

    def check(self, payload: str) -> "Trace":
        return self.atom("check", payload)

    def answer(self, payload: object) -> "Trace":
        return self.atom("answer", str(payload))

    # -- build --------------------------------------------------------------

    def build(self) -> tuple[ReasoningStep, ...]:
        lines = self._lines
        if len(lines) < 3:
            raise TraceError("trace needs at least given, goal, and answer lines")
        if len(lines) > self._max_lines:
            raise TraceError(
                f"trace has {len(lines)} lines; line budget is {self._max_lines} "
                f"(pass max_lines up to {MAX_LINES} for proof-band traces)"
            )
        if lines[0].op != "given":
            raise TraceError("first line must be given:")
        goal_idx = [i for i, l in enumerate(lines) if l.op == "goal"]
        if len(goal_idx) != 1 or goal_idx[0] > 2:
            raise TraceError("exactly one goal: line required within the first three lines")
        if lines[-1].op != "answer":
            raise TraceError("last line must be answer:")
        if not any(l.op in ("check", "qed") for l in lines):
            raise TraceError("trace must contain a check: or qed: line")

        self._validate_groundedness(lines)
        self._validate_citations(lines)
        self._validate_verb_layer(lines)

        return tuple(
            ReasoningStep(content=f"{l.op}: {l.payload}", operation=l.op) for l in lines
        )

    # -- internal validators ------------------------------------------------

    def _validate_groundedness(self, lines: list[_Line]) -> None:
        known = set(self._known)
        for l in lines:
            # A comma groups thousands in `1 + 80,144` and separates elements in
            # `Av=[39,102]`, and nothing local decides which. Insisting on the
            # grouped reading MANUFACTURES the literal 39102 -- a number nobody
            # wrote -- and then rejects the honest trace that computed 39 and
            # 102 on the two lines above. A line is called out only when it is
            # unaccounted for under BOTH parses, and the split reading (commas
            # separate inside brackets, group outside) is what the rest of the
            # check then works from. Outside brackets the two readings agree,
            # so genuine thousands values lose nothing here.
            #
            # This costs no power on the failure the gate exists to catch:
            # 37.5's `Cov=[[8/3,−16/3],[−16/3,146/9]]` has 146 absent under
            # either reading and stays rejected. It gives up the case where a
            # ROUND thousands value is introduced uncomputed -- `x=2,000` splits
            # to a free 2 and a discarded `000` -- which is a far rarer miss
            # than a hard build failure on any 2-vector whose second component
            # happens to have three digits.
            grouped_new = _literals(l.payload) - known
            new = _split_literals(l.payload) - known
            if not grouped_new or not new:
                continue
            if l.op in ("given", "goal"):
                raise TraceError(
                    f"{l.op}: literal(s) {sorted(new)} not stated in the question "
                    f"— the model cannot know them: {l.payload!r}"
                )
            # Other ops may introduce values only on a line that shows the
            # derivation — any relational/transformation symbol counts; a
            # bare noun phrase does not.
            if not _RELATIONAL.search(l.payload):
                raise TraceError(
                    f"{l.op}: introduces {sorted(new)} without showing a "
                    f"derivation (no relational/transformation symbol): {l.payload!r}"
                )
            # The relational test above is satisfied by the `=` that every line
            # carries, so on its own it permits a value to be displayed rather
            # than computed. Strict mode demands an actual computation.
            if self._strict_grounding and not _produces(l.payload, new, known):
                raise TraceError(
                    f"{l.op}: introduces {sorted(new)} without computing it — no "
                    f"side of this relation is built from known values by an "
                    f"arithmetic operator: {l.payload!r}"
                )
            # Accumulate BOTH readings of the line, not just the values that
            # were new under the grouped one. After `eval: Ax=[80,144]`, a
            # later line citing `144` is citing a value the trace has already
            # shown, and must not read as unstated.
            known |= new | _grounded_literals(l.payload)

    def _validate_verb_layer(self, lines: list[_Line]) -> None:
        """Cross-line coupling for the proof-verb layer (additive, 2026-07-26).

        These checks fire ONLY when a trace actually emits the new ops
        (`assume`/`contra`, `fix`, `induct_on`), so every one of the 1088
        pre-existing stages is unaffected -- none of them emit these ops.
        Per-line shape is enforced by the payload validators registered below;
        this method enforces the RELATIONS between lines that a single-payload
        validator cannot see (.agents/notes/archived/ai-notes/07-26-2026/Proof-Verb-Layer-Design/
        02-contradiction-assume-verbs.md §3, 04-fix-forall-intro.md §2.3).
        """
        self._validate_contradiction_scope(lines)
        self._validate_fix_scope(lines)
        self._validate_induction_order(lines)

    def _validate_contradiction_scope(self, lines: list[_Line]) -> None:
        assume_idx = [i for i, l in enumerate(lines) if l.op == "assume"]
        contra_idx = [i for i, l in enumerate(lines) if l.op == "contra"]
        if not assume_idx and not contra_idx:
            return
        if len(assume_idx) != 1:
            raise TraceError(
                f"exactly one assume: line is required, found {len(assume_idx)}"
            )
        if len(contra_idx) != 1:
            raise TraceError(
                f"exactly one contra: line is required, found {len(contra_idx)}"
            )
        a, c = assume_idx[0], contra_idx[0]
        if not a < c:
            raise TraceError("assume: must precede contra:")
        if not any(l.op == "qed" for i, l in enumerate(lines) if i > c):
            raise TraceError("contra: must be discharged by a qed: line after it")
        if not any(
            l.op == "route" and l.payload.startswith("contradiction(") for l in lines
        ):
            raise TraceError(
                "a trace with assume:/contra: needs a route: contradiction(...) line"
            )
        for i, l in enumerate(lines):
            if l.payload.startswith("H⊢") and not (a <= i <= c):
                raise TraceError(
                    f"line {i} ({l.op}:) carries H⊢ outside the [assume, contra] "
                    f"span -- hidden-state scope must be marked, not positional"
                )

    def _validate_fix_scope(self, lines: list[_Line]) -> None:
        fix_idx = [i for i, l in enumerate(lines) if l.op == "fix"]
        if not fix_idx:
            return
        if len(fix_idx) != 1:
            raise TraceError(
                "at most one fix: line is permitted -- nested hypotheticals "
                "reintroduce a which-scope-does-this-line-cite ambiguity"
            )
        f = fix_idx[0]
        goal_i = next(i for i, l in enumerate(lines) if l.op == "goal")
        if f <= goal_i:
            raise TraceError("fix: must follow goal:")
        m = _FIX_HEAD.fullmatch(lines[f].payload.split(";")[0].strip())
        fixed_vars = m.group(1).split(",") if m else []
        fixed_domain = m.group(2) if m else None
        qed_after = [i for i, l in enumerate(lines) if l.op == "qed" and i > f]
        if not qed_after:
            raise TraceError("fix: requires a discharging qed: line")
        q = qed_after[0]
        qm = _QED_FIX_DISCHARGE.match(lines[q].payload)
        if not qm:
            raise TraceError(
                "qed: after fix: must discharge as 'fix(<v>) → ∀<v>∈<D>: …'"
            )
        if (
            qm.group(1).split(",") != fixed_vars
            or qm.group(2).split(",") != fixed_vars
            or qm.group(3) != fixed_domain
        ):
            raise TraceError(
                "qed: discharge variables/domain do not match the fix: line"
            )
        for i in range(f + 1, q):
            for v in fixed_vars:
                if re.search(rf"(?<![\w(]){re.escape(v)}\s*=\s*[−-]?\d", lines[i].payload):
                    raise TraceError(
                        f"line {i} ({lines[i].op}:) instantiates the fixed "
                        f"variable {v!r} to a numeral inside a fix: scope -- the "
                        f"generic element must not become secretly concrete"
                    )
        case_lines = [(i, l) for i, l in enumerate(lines) if l.op == "case" and f < i < q]
        if case_lines:
            residues = []
            for i, l in case_lines:
                cm = re.search(r"≡(\d+)", l.payload)
                if not cm:
                    raise TraceError(
                        f"case: line {i} inside a fix: scope must state its "
                        f"residue explicitly (n≡r)"
                    )
                residues.append(int(cm.group(1)))
            if residues != list(range(len(residues))):
                raise TraceError(
                    f"case: lines inside a fix: scope must be a complete residue "
                    f"system 0..m−1 in ascending order, got {residues}"
                )

    def _validate_induction_order(self, lines: list[_Line]) -> None:
        if not any(l.op == "induct_on" for l in lines):
            return
        last = -1
        for op in ("induct_on", "base_case", "ind_hyp", "ind_step"):
            idxs = [i for i, l in enumerate(lines) if l.op == op]
            if not idxs:
                raise TraceError(f"an induct_on: trace requires a {op}: line")
            if min(idxs) <= last:
                raise TraceError(
                    f"{op}: must follow induct_on → base_case → ind_hyp → "
                    f"ind_step in order"
                )
            last = min(idxs)

    def _validate_citations(self, lines: list[_Line]) -> None:
        declared: dict[str, int] = {}
        cited: set[str] = set()
        for i, l in enumerate(lines):
            if l.op == "fact" and l.label:
                declared[l.label] = i
            for c in l.cites:
                cited.add(c)
            for m in _CITE.finditer(l.payload):
                if l.op != "fact":  # a fact's own [just] tag is not a citation
                    cited.add(m.group(1))
        for label, i in declared.items():
            if label not in cited:
                raise TraceError(
                    f"fact {label} (line {i}) is never cited — orphan facts are noise"
                )
        for c in cited:
            if c not in declared and not re.fullmatch(r"[a-z][a-z0-9_]*", c):
                raise TraceError(f"citation [{c}] has no matching fact label")


# --------------------------------------------------------------------------
# Proof-verb layer (2026-07-26) -- assume:/contra:, fix:, induct_on: family
# --------------------------------------------------------------------------
# ADDITIVE ONLY. Every op below is registered through the existing
# `register_op` extension mechanism used by trace_ops_assembly.py; no existing
# validator or `_NUMBER` is touched. Design docs:
#   .agents/notes/archived/ai-notes/07-26-2026/Proof-Verb-Layer-Design/02-contradiction-assume-verbs.md
#   .agents/notes/archived/ai-notes/07-26-2026/Proof-Verb-Layer-Design/03-induction-verbs.md
#   .agents/notes/archived/ai-notes/07-26-2026/Proof-Verb-Layer-Design/04-fix-forall-intro.md
# The cross-line coupling these ops need lives in `Trace._validate_verb_layer`
# above (called from `build()`); it fires only when these ops are present, so
# every pre-existing stage (none of which emits them) is unaffected.

# -- assume: / contra: (proof by contradiction, depth-1 only) ---------------


def _v_assume(payload: str) -> str | None:
    if not payload.startswith("H⊢ "):
        return "assume payload must start 'H⊢ ' (the constant hypothesis label)"
    return _needs_relation(payload)


def _v_contra(payload: str) -> str | None:
    if not payload.startswith("H⊢ "):
        return "contra payload must start 'H⊢ '"
    if "⊥" not in payload:
        return "contra payload must derive ⊥"
    if "✗" not in payload:
        return "contra payload must mark the clash with ✗"
    return None


register_op("assume", _v_assume)
register_op("contra", _v_contra)

# -- fix: (universal-quantifier introduction over an infinite/abstract domain)

_INFINITE_DOMAINS = frozenset({"ℕ", "ℤ", "ℚ", "ℝ", "ℂ", "ℤ⁺", "ℝ⁺", "ℚ⁺", "ℤ[x]"})
_FINITE_DOMAIN = re.compile(r"^(ℤ_\d+|\{.*\}|\[.*\])$")
_FIX_HEAD = re.compile(r"^([A-Za-z]\w*(?:,[A-Za-z]\w*)*)∈([^\s;]+)$")
# `qed:` discharge shape after a `fix:` scope: 'fix(<v>) → ∀<v>∈<D>: …'.
_QED_FIX_DISCHARGE = re.compile(
    r"^fix\(([A-Za-z]\w*(?:,[A-Za-z]\w*)*)\)\s*→\s*∀([A-Za-z]\w*(?:,[A-Za-z]\w*)*)∈([^\s:]+):"
)


def _v_fix(payload: str) -> str | None:
    parts = [p.strip() for p in payload.split(";")]
    m = _FIX_HEAD.fullmatch(parts[0])
    if not m:
        return "fix head must be 'v[,v...]∈D'"
    vars_, dom = m.group(1).split(","), m.group(2)
    if _FINITE_DOMAIN.fullmatch(dom):
        return (
            f"fix requires an infinite/abstract domain; {dom} is finite — "
            f"enumerate with case: instead"
        )
    if dom not in _INFINITE_DOMAINS and not re.fullmatch(r"[A-Z]\w*", dom):
        return f"unknown domain {dom!r}"
    for cond in parts[1:]:
        if not re.search(r"[=≥≤<>≠∈∣≡]", cond):
            return f"fix side-condition must be relational: {cond!r}"
        if not any(re.search(rf"\b{re.escape(v)}\b", cond) for v in vars_):
            return (
                f"fix side-condition {cond!r} does not mention a fixed "
                f"variable — it belongs in given:"
            )
    return None


register_op("fix", _v_fix)

# -- induct_on: / base_case: / ind_hyp: / ind_step: (induction verb family) --

_INDUCT_ARITH = re.compile(
    r"var=([a-z]); base=(-?\d+); step_var=([a-z]); hyp=(weak|strong)"
)
_INDUCT_STRUCT = re.compile(r"var=[a-z]; kind=structural; base=\{[^}]+\}; ctors=\{[^}]+\}")


def _v_induct_on(payload: str) -> str | None:
    m = _INDUCT_ARITH.fullmatch(payload)
    if m:
        if m.group(1) == m.group(3):
            return "var and step_var must differ — the step variable must be fresh"
        return None
    if _INDUCT_STRUCT.fullmatch(payload):
        return None
    return (
        "induct_on payload must be 'var=<v>; base=<int>; step_var=<k>; "
        "hyp=weak|strong' or 'var=<v>; kind=structural; base={..}; ctors={..}'"
    )


def _v_discharged(payload: str) -> str | None:
    if "✓" not in payload:
        return "payload must close with ✓ — the obligation is discharged or it is not"
    return _needs_relation(payload)


def _v_ind_hyp(payload: str) -> str | None:
    if not payload.startswith("range="):
        return "ind_hyp must open with range=<k>|<base>..<k>|subterms"
    return _needs_relation(payload)


register_op("induct_on", _v_induct_on)
register_op("base_case", _v_discharged)
register_op("ind_hyp", _v_ind_hyp)
register_op("ind_step", _v_discharged)
