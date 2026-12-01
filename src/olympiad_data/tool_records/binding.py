"""Slot binding DRAFTING: which question number or operator fills each slot.

This module drafts the `bind:` lines of a lane block (STYLE v2.2, P-A). It is
not read at admission: the emitter fills from the lane block's own `bind:`
lines (`lane_spec.fill_record_body`). Use it through
`python -m olympiad_data.tool_records.admission bind --lock OUT.json` when a
new lane block needs its bind lines, and copy the reviewed result into the
block. What follows describes the inference.

A lane template writes `#k` ("a numeric literal the question states"), `#qN`
and `@k` (STYLE.md §8.4.2). The linter reads a slot by matching a finished
body, so it never needs to know which question number `#1` is. The emitter
goes the other way and needs a **binding**: slot -> reference into the
question. References:

    qN     the N-th question number, merged reading, no sign  (`1,476` -> 1476)
    sN     the N-th question number with its unary minus, if the question has one
    qN.i   the i-th part of the N-th number read as a list (`(119,120,169)`)
    oN     the N-th operator glyph inside the question's `$...$` spans,
           transcribed by the STYLE.md §4.3 table (`\\times` -> `*`); a unary
           minus is part of its number, not an operator

A binding is a function of the **binding key**: the substage, the lane block,
`lane_spec.template_key` of the draw's unspun question template, and the
shape of each question number (`i` integer, `d` decimal, `cK` a comma group
of K parts). Every part of the key is read from the question and the lane
contract, so the body stays a function of the question (the pretraining
contract).

Inference runs over a fixed seed range and writes a draft lock file. For a Python block it enumerates every alternative
template and every injective slot -> reference map, drops fills that break the
static rules (parse, canonical print, grounding, no float literal), runs the
rest in the executor, and keeps the candidates that print the DSL answer on
**every** draw of the key. An exemplar record of the key, when one exists,
decides among survivors (it is the family agent's reviewed choice); with no
exemplar, survivors that differ only by a permutation of the same references,
over at least `MIN_TIE_DRAWS` draws, take the question order (STYLE.md §4.3,
"operands keep the question's order"); anything else leaves the key unbound.
A Lean block is bound from its exemplars only (a Lean statement cannot be
checked by execution); the kernel check at admission catches a wrong binding.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.canon_printer import canonical_python

LOCK_VERSION = 1
MIN_TIE_DRAWS = 8

# ---------------------------------------------------------------- question atoms

_MINUS_GLYPHS = ("-", "−")
# STYLE.md §4.3 glyph table, extended to the relations `@k` may stand for.
_OP_TOKENS = [
    (r"\\times", "*"), (r"\\cdot", "*"), (r"\\div", "/"), (r"\\\+", "+"), (r"\\-", "-"),
    (r"\\leq?(?![a-zA-Z])", "≤"), (r"\\geq?(?![a-zA-Z])", "≥"), (r"\\neq?(?![a-zA-Z])", "≠"), (r"\\mid(?![a-zA-Z])", "∣"),
    (r"×", "*"), (r"·", "*"), (r"÷", "/"), (r"−", "-"), (r"\+", "+"), (r"-", "-"), (r"\*", "*"), (r"/", "/"),
    (r"\^", "**"), (r"=", "="), (r"<", "<"), (r">", ">"), (r"≤", "≤"), (r"≥", "≥"), (r"≠", "≠"), (r"∣", "∣"), (r"%", "%"),
]
_OP_RX = re.compile("|".join(f"(?:{p})" for p, _ in _OP_TOKENS))
_OP_MAP = [(re.compile(p), v) for p, v in _OP_TOKENS]


_is_unary_minus = LS._is_unary_minus  # one sign rule for the drafting binder and the fill (v2.3: a letter run inside math is a product)


def _math_spans(q: str) -> list:
    return [(m.start(1), m.end(1)) for m in re.finditer(r"\$([^$]*)\$", q)]


@dataclass
class Atoms:
    """The question as binding references (see module docstring)."""

    nums: list  # [LS.QNum]
    signed: list  # [bool] a unary minus directly before the number
    ops: list  # [str] transcribed operator texts, question order
    shape: str

    @classmethod
    def of(cls, q: str) -> "Atoms":
        matches = LS._qnum_matches(q)
        nums = LS.question_numbers(q)
        signed = []
        minus_at = set()
        for m in matches:
            i = m.start() - 1
            s = i >= 0 and q[i] in _MINUS_GLYPHS and _is_unary_minus(q, i)
            signed.append(s)
            if s:
                minus_at.add(i)
        ops = []
        for a, b in _math_spans(q):
            for m in _OP_RX.finditer(q, a, b):
                if m.start() in minus_at:
                    continue
                if m.group(0) in _MINUS_GLYPHS and _is_unary_minus(q, m.start()):
                    continue
                for rx, val in _OP_MAP:
                    if rx.fullmatch(m.group(0)):
                        ops.append(val)
                        break
        shape = ",".join("d" if "." in n.merged else ("i" if len(n.parts) == 1 else f"c{len(n.parts)}") for n in nums)
        return cls(nums, signed, ops, shape)

    def value(self, ref: str) -> str | None:
        """The text a reference stands for, or None when the question has no
        such position."""
        kind, rest = ref[0], ref[1:]
        if kind == "o":
            n = int(rest)
            return self.ops[n - 1] if 1 <= n <= len(self.ops) else None
        if "." in rest:
            n, i = (int(x) for x in rest.split("."))
            if not 1 <= n <= len(self.nums):
                return None
            parts = self.nums[n - 1].parts
            return parts[i - 1] if len(parts) > 1 and 1 <= i <= len(parts) else None
        n = int(rest)
        if not 1 <= n <= len(self.nums):
            return None
        text = self.nums[n - 1].merged
        return f"-{text}" if kind == "s" and self.signed[n - 1] else text

    def number_refs(self) -> list:
        out = []
        for n, qn in enumerate(self.nums, 1):
            out.append(f"q{n}")
            if self.signed[n - 1]:
                out.append(f"s{n}")
            if len(qn.parts) > 1:
                out += [f"q{n}.{i}" for i in range(1, len(qn.parts) + 1)]
        return out

    def op_refs(self) -> list:
        return [f"o{i}" for i in range(1, len(self.ops) + 1)]


def _position(ref: str) -> tuple:
    """(number index, part index or None) of a number reference."""
    n, _, i = ref[1:].partition(".")
    return (n, i or None)


def _conflicts(pos: tuple, used: frozenset) -> bool:
    """Two references conflict when they read the same number, or when one
    reads the whole number and the other one of its parts."""
    return any(u[0] == pos[0] and (u[1] is None or pos[1] is None or u[1] == pos[1]) for u in used)


# ---------------------------------------------------------------- templates and fill

@dataclass(frozen=True)
class Slot:
    name: str  # "#1", "#q2", "@1"
    kind: str  # "num" or "op"


class BindError(Exception):
    """A template the binder cannot fill (an unsupported slot kind, a slot
    without a reference). Reported, never swallowed."""


def template_slots(template: str) -> list:
    """The slots of a Python template or Lean signature, in first-occurrence
    order. `#(k)` is the slot `#k` in argument position."""
    out, seen = [], set()
    for m in LS._SLOT.finditer(template):
        g = m.groupdict()
        if g["run"]:
            raise BindError(f"slot ##{g['run']} (a literal run) is not bound by position; the lane needs an explicit binding")
        if g["free"] or g["pm"]:
            raise BindError("`$k` and `±` belong to `hints:` only")
        if g["let"]:
            raise BindError(f"slot %{g['let']} (a question letter, STYLE v2.3) is bound by a written `vN`; the binder drafts number and operator slots only")
        if g["hole"] or g["harg"]:
            continue
        if g["qn"]:
            name, kind = f"#q{g['qn']}", "num"
        elif g["arg"] or g["num"]:
            name, kind = f"#{g['arg'] or g['num']}", "num"
        else:
            name, kind = f"@{g['op']}", "op"
        if name not in seen:
            seen.add(name)
            out.append(Slot(name, kind))
    return out


def fill(template: str, binding: dict, atoms: Atoms, holes: list | None = None) -> str:
    """The template with every slot replaced by the question text its
    reference names. `holes` fill `?k` / `?(k)` (Lean)."""

    def one(m):
        g = m.groupdict()
        if g["hole"] or g["harg"]:
            if holes is None:
                raise BindError("a hole slot outside a Lean template")
            k = int(g["hole"] or g["harg"])
            return LS.paren(holes[k - 1]) if g["harg"] else holes[k - 1]
        if g["qn"]:
            name = f"#q{g['qn']}"
        elif g["arg"] or g["num"]:
            name = f"#{g['arg'] or g['num']}"
        elif g["op"]:
            name = f"@{g['op']}"
        else:  # `%k` letters (v2.3) and the retired hint slots: the drafting binder does not fill them
            raise BindError(f"slot {m.group(0)} cannot be filled")
        ref = binding.get(name)
        if ref is None:
            raise BindError(f"slot {name} has no reference")
        val = atoms.value(ref)
        if val is None:
            raise BindError(f"slot {name} = {ref}: the question has no such position")
        return LS.paren(val) if g["arg"] else val

    return LS._SLOT.sub(one, template)


def static_problems(body: str, atoms: Atoms, wording: set) -> list:
    """STYLE.md rules checked before any run: the body parses, equals its
    canonical print (L21), has no float literal (L26), and every question
    number except `wording:` reaches it (L30)."""
    try:
        tree = ast.parse(body)
    except SyntaxError as exc:
        return [f"does not parse: {exc.msg}"]
    out = []
    if canonical_python(body) != body:
        out.append("not canonical")
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            out.append(f"float literal {node.value!r}")
    have = set(LS.python_numbers(body))
    for qn in atoms.nums:
        if qn.merged in wording or qn.found_in(have):
            continue
        out.append(f"question number {qn.text} does not reach the program")
    return out


def python_templates(lane) -> list:
    return LS.python_templates(lane.body)


def candidate_bindings(template: str, atoms: Atoms) -> list:
    """Every injective slot -> reference map for one draw's atoms, in a fixed
    order (question order first), as dicts."""
    slots = template_slots(template)
    choices = []
    for s in slots:
        if s.kind == "op":
            choices.append(atoms.op_refs())
        elif s.name.startswith("#q"):
            n = int(s.name[2:])
            refs = [f"q{n}"] + ([f"s{n}"] if n <= len(atoms.signed) and atoms.signed[n - 1] else [])
            choices.append(refs if n <= len(atoms.nums) else [])
        else:
            choices.append(atoms.number_refs())
    out = []

    def rec(i, used, cur):
        if i == len(slots):
            out.append(dict(cur))
            return
        for ref in choices[i]:
            pos = _position(ref) if slots[i].kind == "num" else None
            if pos is not None and _conflicts(pos, used):
                continue
            cur[slots[i].name] = ref
            rec(i + 1, used | ({pos} if pos is not None else set()), cur)
            del cur[slots[i].name]

    rec(0, frozenset(), {})
    return out


# ---------------------------------------------------------------- keys and digests

def block_id(lane) -> str:
    return f"{lane.get('stage')}|{' '.join(lane.lanes)}"


def lane_digest(lane) -> str:
    blob = json.dumps({"h": lane.header, "m": lane.many, "b": lane.body}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def binding_key(lane, template: str, question: str) -> str:
    return f"{block_id(lane)}|{LS.template_key(template)}|{Atoms.of(question).shape}"


# ---------------------------------------------------------------- the lock

@dataclass
class Lock:
    entries: dict = field(default_factory=dict)  # key -> {"alt", "slots", "draws", "lane_digest", "generator_digest", "source"}
    unbound: dict = field(default_factory=dict)  # key -> {"reason", "draws", "lane_digest", "generator_digest"}

    def to_json(self) -> str:
        return json.dumps({"version": LOCK_VERSION, "entries": self.entries, "unbound": self.unbound},
                          indent=1, sort_keys=True, ensure_ascii=False) + "\n"

    @classmethod
    def load(cls, path: Path) -> "Lock":
        data = json.loads(Path(path).read_text())
        if data.get("version") != LOCK_VERSION:
            raise BindError(f"{path}: lock version {data.get('version')} is not {LOCK_VERSION}")
        return cls(data["entries"], data["unbound"])

    def digest(self, key: str) -> str:
        e = self.entries.get(key)
        return hashlib.sha256(json.dumps(e, sort_keys=True).encode()).hexdigest()[:16] if e else ""


# ---------------------------------------------------------------- inference

@dataclass
class KeyDraws:
    lane: object
    key: str
    draws: list = field(default_factory=list)  # [Draw]


def exemplar_binding(template: str, body_or_sig: str, question: str, holes: list | None = None) -> dict | None:
    """The binding an exemplar record uses: match its text to the template
    with the linter's matcher, then locate each slot text in its question.
    None when it does not match or a slot text is at no question position."""
    atoms = Atoms.of(question)
    qnums = LS.question_numbers(question)
    try:
        m = LS.match_template(template, body_or_sig, holes or [], qnums)
        cands = candidate_bindings(template, atoms) if m is not None else []
    except (LS.TemplateError, BindError):
        return None  # the template does not apply to this record (a hole count or slot kind it cannot take)
    for cand in cands:
        try:
            if fill(template, cand, atoms, holes) == body_or_sig:
                return cand
        except BindError:
            continue
    return None


def _value_of(res, draw, typ: str, read: str | None):
    """True when one executed candidate prints the DSL answer in its form (typed comparator, L95)."""
    if res.rc != 0 or res.err:
        return False
    try:
        printed = C.read_stdout(res.out, typ)
        guessed = C.read_guess(C.to_render_minus(draw.answer), typ, read)
    except C.ValueError_:
        return False
    return C.same_form(guessed, printed, typ)


def infer_python_key(kd: KeyDraws, typing: dict, executor, exemplars: list) -> tuple:
    """Bind one Python key. Returns ("bound", entry) or ("unbound", reason).
    `typing` maps lane -> (type, read). `exemplars` are this key's sampler
    exemplar records."""
    lane = kd.lane
    wording = lane.wording()
    templates = python_templates(lane)
    # survivors: (alt, binding, [body per draw])
    alive = []
    first = kd.draws[0]
    atoms0 = Atoms.of(first.question)
    for alt, tmpl in enumerate(templates):
        try:
            cands = candidate_bindings(tmpl, atoms0)
        except BindError as exc:
            return "unbound", f"template {alt}: {exc}"
        for cand in cands:
            alive.append((alt, cand, []))
    for draw in kd.draws:
        atoms = Atoms.of(draw.question)
        typ, read = typing[draw.lane]
        bodies = []
        for alt, cand, seq in alive:
            try:
                body = fill(templates[alt], cand, atoms)
            except BindError:
                bodies.append(None)
                continue
            bodies.append(None if static_problems(body, atoms, wording) else body)
        todo = sorted({b for b in bodies if b is not None})
        results = dict(zip(todo, executor.run_many(todo))) if todo else {}
        verdict = {b: _value_of(results[b], draw, typ, read) for b in todo}
        nxt = []
        for (alt, cand, seq), body in zip(alive, bodies):
            if body is not None and verdict[body]:
                nxt.append((alt, cand, seq + [body]))
        alive = nxt
        if not alive:
            return "unbound", f"no candidate prints the DSL answer (failed at seed {draw.seed})"
    groups: dict = {}
    for alt, cand, seq in alive:
        groups.setdefault(tuple(seq), []).append((alt, cand))
    chosen, source = None, None
    if exemplars:
        for ex in exemplars:
            for seq, members in groups.items():
                for alt, cand in members:
                    try:
                        if fill(templates[alt], cand, Atoms.of(ex.question)) == ex.body:
                            chosen, source = (alt, cand), "exemplar"
                            break
                    except BindError:
                        continue
                if chosen:
                    break
            if chosen:
                break
        if chosen is None:
            return "unbound", "the key's exemplar body is not among the surviving bindings"
    elif len(groups) == 1:
        chosen, source = next(iter(groups.values()))[0], "unique"
    else:
        members = [ms[0] for ms in groups.values()]
        alts = {a for a, _ in members}
        refsets = {tuple(sorted(c.values())) for _, c in members}
        if len(alts) == 1 and len(refsets) == 1 and len(kd.draws) >= MIN_TIE_DRAWS:
            chosen, source = members[0], "question-order tie-break"
        else:
            return "unbound", f"{len(groups)} different programs print the answer on all {len(kd.draws)} draws"
    alt, cand = chosen
    return "bound", {"alt": alt, "slots": cand, "draws": len(kd.draws), "source": source}


def lean_templates(lane) -> list:
    """[(outcome, surface, template)] of a Lean block: the value outcome's
    `signature:` lines and each label's `verdict:` lines (STYLE.md §5.3)."""
    out = [("(value)", i, t) for i, t in enumerate(lane.list("signature"))]
    for label, ts in lane.verdicts().items():
        out += [(label, i, t) for i, t in enumerate(ts)]
    return out


def infer_lean_key(kd: KeyDraws, exemplars: list, holes_of) -> tuple:
    """Bind one Lean key from its exemplars (`holes_of(exemplar)` gives the
    hole texts of a value exemplar). The binding is the slot map plus the
    question surface; every exemplar of the key must agree on both."""
    if not exemplars:
        return "unbound", "a Lean key is bound from exemplars, and this key has none"
    found = None
    for ex in exemplars:
        sig = next((ln for ln in ex.body.split("\n") if ln.startswith("theorem t")), None)
        hit = None
        for outcome, surface, tmpl in lean_templates(kd.lane):
            holes = holes_of(ex) if outcome == "(value)" else []
            b = exemplar_binding(tmpl, sig, ex.question, holes)
            if b is not None:
                # a template shared by every surface serves them all: take the surface from a many-template outcome
                many = len(kd.lane.list("signature") if outcome == "(value)" else kd.lane.verdicts()[outcome]) > 1
                hit = (surface if many else None, b)
                if many:
                    break
        if hit is None:
            return "unbound", f"exemplar seed {ex.seed}: its signature matches no template with a question-position binding"
        if found is not None and (found[1] != hit[1] or None not in (found[0], hit[0]) and found[0] != hit[0]):
            return "unbound", f"exemplars disagree: {found} vs {hit}"
        found = (hit[0] if hit[0] is not None else (found[0] if found else None), hit[1])
    surface, b = found
    return "bound", {"surface": surface or 0, "slots": b, "draws": len(kd.draws), "source": "exemplar"}
