"""The emitter: lane block + draw -> record body -> record bytes, and the
static checks and kernel checks admission applies to a body.

The body itself is the lane block's fill (`lane_spec.fill_record_body`, STYLE
v2.2): the `bind:` line that selects the question, the program template or the
outcome's signature template, the holes derived from the guess by `type:`,
`read:` and `hole-type:`, and the `proof:` lines. The linter checks that every
exemplar equals this fill byte for byte (L83), so the emitter and the linter
cannot disagree about a body. This module adds what admission needs on top:

* Python: the static rules before any run (parse, canonical print, no float
  literal, grounding: STYLE §4, L21/L26/L30; v2.3 L93: every sympy symbol
  is a letter the question writes, reject code `ungrounded_name`; v2.6 L97:
  every `&k` slot holds a question structure and every question structure
  reaches the program, reject code `ungrounded_structure`; v2.7 L97: the
  same for every `~k` slot and every formula the question states, reject
  code `ungrounded_formula`; v2.4 L94:
  every module name and member the program uses is kept by the API manifest,
  reject code `api_not_kept`);
* v2.4 (K1): a bind line with program variants emits the variant the draw
  key picks (`lane_spec.DrawKey`), so `emit` takes the key;
* Lean: grounding of the statement (L31) and the theorems kernel-checked
  beside `t` (`lane_spec.check_theorems`, the one source the linter also
  calls: `u`, the refutations, the non-vacuity witness);
* the record bytes (STYLE §2).

Spec 03 (STYLE §8.5): a lane block with `op:` lines is an op lane. `emit`
routes it to the op compiler (`ops.compile.compile_lane`), which returns the
same `Filled` and typing, and applies the same Python static checks to the
compiled body; the question numbers an emitter consumed (the `= 0` of
`sympy.solve(lhs, x)`) count as `wording:`. A raw-template Python lane of a
family file whose header says `Op lanes: migrated` must state `why-raw:`
(reject code `raw_lane_unexplained`). The template path is unchanged.

Spec 03 T-405 (L-3): the theorems kernel-checked beside a Lean op lane's `t`
come from the builders in `ops/lean.py`, not from the lane's slot map (an op
lane has none): `Statement.uniqueness` (`u`, `ht`) and `lean.exclusivity` (the
refutations of the other outcomes and, through `Statement.witness`, `w`). The
compiled Lean op arrives as `Emitted.lean_op` (a `LeanOp`); `check_theorems`
routes an op lane there and refuses one without it. `emit_op` compiles a
Lean op lane through `ops.compile.compile_lane` (`ops.lean.compile_lean_lane`,
T-403) and checks that every question number reaches the statement.

Every failure is an `EmitError` with an admission reject code.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from olympiad_data.core.record_format import render_tool_record
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import binding as B
from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.family import EOS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import lean as L

EMITTER_VERSION = "tool-records-emitter-6 (Spec 03 §3.1: Python rows carry `response`, the exact stdout)"
VALUE = LS.VALUE_OUTCOME
CLAIM = LS.CLAIM_OUTCOME


class EmitError(Exception):
    """A draw the emitter cannot turn into a record. Carries a reject code."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


def render_record(question: str, tool: str, body: str, guess: str) -> str:
    """STYLE.md §2: the record bytes (the tag format of the tool record grammar
    in ``core.record_format.render_tool_record``, which the think_boxed format
    of the SmolLM2 runs shares)."""
    return render_tool_record(
        question, tool, body, guess,
        tool_open="<|tool|>", tool_close="<|/tool|>",
        answer_open="<|A|>", answer_close="<|/A|>", eos=EOS,
    )


@dataclass(frozen=True)
class Emitted:
    """One filled body with the facts admission needs about it."""

    body: str
    tool: str
    outcome: str  # "(value)", "(claim)" or a label
    kind: str  # "value", "claim" or "verdict" (a Python label outcome is "verdict" too)
    typing: tuple  # (type, read) of the comparator for this outcome
    filled: object  # the LS.Filled
    lean_op: "LeanOp | None" = None  # a Lean op lane's builder statements (T-405 L-3); None on every other path


@dataclass(frozen=True)
class LeanOp:
    """What a compiled Lean op lane hands `check_theorems` (Spec 03 §3.6): the
    builder `Statement` of the record, the `Statement` of every other outcome
    of the op at this instance, the tactic lines refuting each of them given
    `t` (`lean.exclusivity`), the proof lines of the witness `w` when the
    statement can be vacuous, and the proof of `u` when the pinning form does
    not decide it (`Statement.uniqueness_proof` is None). `ops.lean.
    compile_lean_lane` builds it from an `op:` line (T-403)."""

    statement: L.Statement
    others: Mapping = field(default_factory=dict)  # outcome label or `(value)` -> Statement
    refutes: Mapping = field(default_factory=dict)  # outcome label or `(value)` -> tactic lines
    witness: tuple | None = None
    uniqueness_proof: str | None = None


def record_kind(outcome: str, tool: str) -> str:
    """A Python record is always `value` (STYLE §8.1: the program prints the
    answer, label or number). A Lean pattern label (`converges, S=$0`) is a
    value record: its captures are holes (STYLE v2.2)."""
    if tool == "python" or outcome == VALUE or LS.is_pattern(outcome):
        return "value"
    return "claim" if outcome == CLAIM else "verdict"


def python_checks(filled, question: str, wording: set) -> None:
    """The static checks of a Python body (template or op lane): canonical,
    no float, grounded (L30, L93, L97), API manifest (L94)."""
    problems = B.static_problems(filled.body, B.Atoms.of(question), wording)
    if problems:
        code = "not_canonical" if problems == ["not canonical"] else ("ungrounded" if all("reach" in p for p in problems) else "fill_error")
        raise EmitError(code, "; ".join(problems))
    names = LS.symbol_name_problems(filled.body, question, filled.template)
    if names:  # STYLE v2.3 L93: a sympy symbol is a letter the question writes
        raise EmitError("ungrounded_name", "; ".join(names))
    structs = LS.structure_problems(filled.body, question, filled.template)
    if structs:  # STYLE v2.6 L97: a `&k` holds a question structure, and every question structure reaches the program
        raise EmitError("ungrounded_structure", "; ".join(structs))
    forms = LS.formula_problems(filled.body, question, filled.template)
    if forms:  # STYLE v2.7 L97: a `~k` holds a question formula, and every question formula reaches the program
        raise EmitError("ungrounded_formula", "; ".join(forms))
    api = API.l94_problems(filled.body)
    if api:  # STYLE v2.4 L94: the program uses only names the API manifest keeps
        raise EmitError("api_not_kept", "; ".join(api))


def emit_op(lane, question: str, guess: str, key: LS.DrawKey | None = None) -> Emitted:
    """An op lane's body (Spec 03): compiled from the `op:` line the question
    selects, the variant the draw key picks, with the static checks of its
    tool. A Lean op lane (T-403) carries its builder statements in
    `Emitted.lean_op`, which `check_theorems` reads."""
    try:
        c = OC.compile_lane(lane, question, guess, key)
    except OC.CompileError as exc:
        raise EmitError(exc.code, exc.detail) from None
    if lane.get("tool") == "lean":
        lean_grounding(c.filled.signature, question, lane.wording())
        return Emitted(c.filled.body, "lean", c.filled.outcome, record_kind(c.filled.outcome, "lean"), c.typing,
                       c.filled, c.lean_op)
    python_checks(c.filled, question, lane.wording() | set(c.consumed))
    return Emitted(c.filled.body, "python", c.filled.outcome, record_kind(c.filled.outcome, "python"), c.typing, c.filled)


def emit(lane, question: str, guess: str, key: LS.DrawKey | None = None) -> Emitted:
    """The body of one draw, with the static checks of its tool. `key` is the
    draw's (stage, lane, seed); it picks the program variant of a bind line
    that lists several (a missing key is then the reject `no_draw_key`).
    An op lane goes to the op compiler (`emit_op`)."""
    if lane.is_op_lane:
        return emit_op(lane, question, guess, key)
    raw = OC.raw_lane_problem(lane)
    if raw:  # Spec 03 §3.7: in a migrated family file a raw template names the op it misses
        raise EmitError("raw_lane_unexplained", raw)
    try:
        filled = LS.fill_record_body(lane, question, guess, key)
    except LS.FillError as exc:
        raise EmitError(exc.code, exc.detail) from None
    tool = lane.get("tool")
    typing = LS.outcome_typing(lane, filled.outcome, guess)
    if typing[0] is None:
        raise EmitError("lane_typing_missing", f"the lane block declares no `type:` for outcome {filled.outcome!r}")
    if tool == "python":
        python_checks(filled, question, lane.wording())
    else:
        lean_grounding(filled.signature, question, lane.wording())
    return Emitted(filled.body, tool, filled.outcome, record_kind(filled.outcome, tool), typing, filled)


def lean_grounding(signature: str, question: str, wording: set) -> None:
    """Every question number reaches a Lean record's statement (L31), unless
    the lane names it in `wording:`."""
    have = set(LS.statement_numbers(signature))
    missing = [qn.text for qn in LS.question_numbers(question) if qn.merged not in wording and not qn.found_in(have)]
    if missing:
        raise EmitError("ungrounded", f"question numbers {missing} do not reach the statement")


def lean_op_theorems(op: LeanOp) -> tuple:
    """(extra Lean text, theorem names beginning with `t`) beside a Lean op
    lane's record: the set `lane_spec.check_theorems` gives a template lane,
    built from the op's statements. `u` and `ht` for a valued statement
    (`Statement.uniqueness`), then the refutations and `w`
    (`lean.exclusivity`, which writes `w` through `Statement.witness`)."""
    own = op.statement
    parts, names = [], ["t"]
    try:
        if own.kind == "value" and own.holes:
            parts.append(own.uniqueness(op.uniqueness_proof))
            names += ["u", "ht"]
        witness = None if op.witness is None else list(op.witness)
        ex, ex_names = L.exclusivity(own, dict(op.others), {k: list(v) for k, v in op.refutes.items()}, witness)
    except L.LeanBuildError as exc:
        raise EmitError(exc.code, exc.detail) from None
    except LS.TemplateError as exc:
        raise EmitError("fill_error", str(exc)) from None
    return "\n".join(parts + ex), tuple(names + ex_names)


def check_theorems(lane, em: Emitted) -> tuple:
    """(extra Lean text, theorem names) that admission kernel-checks beside
    `t`: `lane_spec.check_theorems`, the set the linter checks for an
    exemplar, including the non-vacuity witness. An op lane has no slot map:
    its set comes from its builder statements (`lean_op_theorems`)."""
    if lane.is_op_lane:
        if em.lean_op is None:
            raise EmitError("lean_op_uncompiled", "an op lane's Lean record carries no builder statements (Spec 03 T-403)")
        return lean_op_theorems(em.lean_op)
    f = em.filled
    holes = f.holes if LS.has_holes(lane, f.outcome) else []  # as the linter passes them (L56/L57)
    try:
        return LS.check_theorems(lane, f.outcome, f.surface, f.signature, f.match, holes)
    except LS.FillError as exc:
        raise EmitError(exc.code, exc.detail) from None
    except LS.TemplateError as exc:
        raise EmitError("fill_error", str(exc)) from None


def guess_of(answer: str) -> str:
    """The record's guess: the DSL answer with U+2212 minus (STYLE §3)."""
    return C.to_render_minus(answer)
