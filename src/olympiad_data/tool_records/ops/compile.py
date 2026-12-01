"""The op compiler (Spec 03 §3.2-§3.5, task T-242): an `op:` lane + a question
-> the program, as the same `lane_spec.Filled` the template path returns.

    question --transcribe (lane `declare:`)--> Atoms
    lane `op:` lines --select_op (predicate on the question)--> OpLine
    OpLine call tree --resolve refs, type-check (registry)--> every variant
    variant = one emitter per call; the draw key picks one (`DrawKey.variant`)
    emitter Prog + op printer (printer.py) -> symbols, imports, canonical text

What holds by construction (STYLE §8.5):
- grounding (L30, L93, L97): an op line holds references only (a literal is
  refused at parse, `lane_spec.parse_op_line`), so every value is a
  transcriber atom's print; every sympy symbol is declared from a question
  letter the program uses (`ungrounded_name` otherwise); every question
  structure and formula must be referenced (`ungrounded_structure`,
  `ungrounded_formula`); a question number the program drops is an L30
  reject in `emit`, unless the emitter consumed it (`Prog.consumed`: the
  `= 0` that `sympy.solve(lhs, x)` assumes) and it is not the number of an
  argument (`given_numbers`: an argument is a given; only a parameter the op
  declares `determined` may be left out);
- straight-line code, one print, canonical print (L23, §4.4, L98): emitters
  return statements and a result expression; only the compiler prints, and
  it prints through the op's canonical printer;
- canonical layout and imports (L20-L22): the text is assembled and printed
  by `canon_printer`, imports are a function of the names used.

`emit.emit` routes an op lane here and applies the same static checks as the
template path; the linter calls `fill_variants` (every variant, for L84/L85/
L98) as it calls `lane_spec.fill_variants` for a template lane.
"""
from __future__ import annotations

import ast
import builtins
import dataclasses
import functools
import itertools
import keyword
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from olympiad_data.core.text_norm import fold_dashes
from olympiad_data.tool_records import api_surface as API
from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records import noop_steps as NS
from olympiad_data.tool_records.canon_printer import canonical_python
from olympiad_data.tool_records.ops import algebra, arith, discrete, equations, numtheory  # noqa: F401  (registers the ops)
from olympiad_data.tool_records.ops import counting  # noqa: F401  (registers the T-605 counting and probability ops)
from olympiad_data.tool_records.ops import optimization  # noqa: F401  (registers the band 65-66 sympy.Max/Min ops, W-API)
from olympiad_data.tool_records.ops import linalg  # noqa: F401  (registers the band-37 vector-answer ML ops, W-LA33)
from olympiad_data.tool_records.ops import closure_a  # noqa: F401  (registers the band 41-45 rounded-closure counting ops, W-RC41)
from olympiad_data.tool_records.ops import rings  # noqa: F401  (registers the band 39 finite-ring ops, W-AA39)
from olympiad_data.tool_records.ops import closure_b  # noqa: F401  (registers the band-46 orbit op, W-RC46)
from olympiad_data.tool_records.ops import calculus  # noqa: F401  (registers the band-36 prose-expression ops, W-READ)
from olympiad_data.tool_records.ops import optimization_b  # noqa: F401  (registers the band-70 Bellman, minimax and policy-value ops, W-OPT67)
from olympiad_data.tool_records.ops import closure_d  # noqa: F401  (registers the band 53-56 rounded-closure Python ops, W-RC53)
from olympiad_data.tool_records.ops import linalg_b  # noqa: F401  (registers the band 32-33 sympy.Matrix dual-lane ops, W-API2)
from olympiad_data.tool_records.ops import numtheory_b  # noqa: F401  (registers the number-theory dual-lane ops of bands 25, 26, 50, 51, W-API2)
from olympiad_data.tool_records.ops import counting_b  # noqa: F401  (registers the 17.3 subset-count dual-lane op, W-API2)
from olympiad_data.tool_records.ops import curved  # noqa: F401  (registers the band-64 curved-geometry ops, W-G63)
from olympiad_data.tool_records.ops import breadth_b  # noqa: F401  (registers the band 77-79 breadth sibling ops, W-VB76)
from olympiad_data.tool_records.ops import breadth_c  # noqa: F401  (registers the bands 80, 82, 83 and 84 verified-goal breadth Python ops, W-VB80)
from olympiad_data.tool_records.ops import printer as PR
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.printer import Type


class CompileError(Exception):
    """A draw an op lane cannot compile. `code` is the admission reject code."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class Compiled:
    """One compiled program: the `Filled` the template path would return,
    the comparator typing, and the question numbers the op consumed."""

    filled: LS.Filled
    typing: tuple
    consumed: frozenset = frozenset()
    lean_op: object = None  # emit.LeanOp of a Lean op lane (`ops.lean.compile_lean_lane`), else None


@dataclass(frozen=True)
class _Cand:
    """One way to write a sub-tree: statements, the result expression, the
    emitter keys chosen (depth first) and the numbers they consumed."""

    lines: tuple
    result: str
    keys: tuple
    consumed: tuple = ()
    loop: bool = False  # an emitter of the sub-tree declares its search loop (`Emitter.loop`, STYLE §4.3)


@dataclass
class _Ctx:
    atoms: TR.Atoms
    names: list  # the question's name of each structure, or None
    referenced: set = field(default_factory=set)
    functions: set = field(default_factory=set)
    folded: set = field(default_factory=set)  # the question numbers `assemble` folded out of the current program


# ---------------------------------------------------------------- atoms and their types

_SPAN_TYPES = {"Expr": "Expr", "Eq": "Eq", "Rel": "Rel", "Chain": "Chain", "Logic": "Logic",
               "Congruence": "Congruence", "Reduce": "Reduce", "Divides": "Divides", "Blank": "Blank",
               "Convert": "Convert", "List": "Seq", "Tuple": "Seq", "Interval": "Interval", "Function": "Function",
               # W-TR (T-608): sets, membership and the extremum of one expression over a stated domain
               "FiniteSet": "FiniteSet", "SetBuilder": "SetBuilder", "Member": "Member", "Extremum": "Extremum"}


def _unify(types: list) -> Type:
    """The one type of a collection's elements; `Any` for none; mixed raises."""
    known = sorted({str(t) for t in types if t.name != "Any"})
    if not known:
        return Type("Any")
    if len(known) == 1:
        return next(t for t in types if t.name != "Any")
    if set(known) <= {"Int", "Rational"}:
        return Type("Rational")
    # Rows of one matrix, one with a fraction and one without (33.14 `[[0,1],[−1/3,7/6]]`): the same collection
    # kind with element types that unify, element by element (W-API2).
    typed = [t for t in types if t.name != "Any"]
    if len({(t.name, len(t.args)) for t in typed}) == 1 and typed[0].args:
        return Type(typed[0].name, tuple(_unify(list(ps)) for ps in zip(*(t.args for t in typed))))
    raise R.ArgumentTypeError(f"a structure mixes element types {known}")


def structure_type(node: tuple) -> Type:
    """The type of a structure's Python fill (STYLE §8.4.2 fill table, `dN`)."""
    if node[0] == "atom":
        if node[1] == "name":
            return Type("Str")
        return Type("Rational") if ("/" in node[2] or "." in node[2]) else Type("Int")
    _, op, is_map, items = node
    if is_map:
        return Type("Dict", (_unify([structure_type(k) for k, _ in items]), _unify([structure_type(v) for _, v in items])))
    if op == "(":
        return Type("Tuple", tuple(structure_type(x) for x in items)) if items else Type("Tuple", (Type("Any"),))
    elems = [structure_type(x) for x in items]
    nested = any(x[0] == "group" and x[1] in "[{" and not x[2] for x in items)
    return Type("List" if (op == "[" and nested) else "Set", (_unify(elems),))


def atom_type(atom) -> Type:
    if isinstance(atom, TR.MathSpan):
        return Type(_SPAN_TYPES[atom.kind])
    if isinstance(atom, TR.Number):
        return Type(atom.type)
    if isinstance(atom, TR.Letter):
        return Type("Symbol")
    if isinstance(atom, TR.StructureAtom):
        return Type("Structure", (structure_type(atom.node),))
    if isinstance(atom, TR.FormulaAtom):
        return Type("Formula")
    raise TypeError(f"no type for {type(atom).__name__}")


# The STYLE §4.2 import table has one home, `api_surface.ROOTS` (R-9 added `decimal`): a root name and its module,
# `from <module> import <name>` for a class the program uses by name (`Fraction`, `Decimal`). Sorted by module.
_MODULE_ROOTS = tuple(sorted(API.ROOTS, key=lambda r: API.ROOTS[r]))
_IMPORT_LINE = {r: f"from {p[0]} import {p[1]}" if len(p) == 2 else f"import {p[0]}" for r, p in API.ROOTS.items()}
_BUILTINS = frozenset(dir(builtins))
_NAME_BEFORE = re.compile(r"([A-Za-zΑ-Ωα-ω][A-Za-z0-9_Α-Ωα-ω]*) ?[=:∈] ?$")


def structure_names(question: str, atoms: TR.Atoms) -> list:
    """The question's name for each structure (`L` in `L=[a,c]`), or None
    when the question gives none or the name cannot be a program name (a
    keyword, a builtin, a module root, a question letter)."""
    letters = {l.name for l in atoms.letters}
    out, cursor = [], 0
    for s in atoms.structures:
        start = question.find(s.text, cursor)
        if start < 0:
            raise CompileError("unresolved_reference", f"structure {s.ref} {s.text!r} is not in the question text")
        cursor = start + len(s.text)
        m = _NAME_BEFORE.search(question[:start])
        name = m.group(1) if m else None
        if name is not None and (keyword.iskeyword(name) or name in _BUILTINS or name in _MODULE_ROOTS
                                 or name in letters or not name.isidentifier()):
            name = None
        out.append(name)
    return out


def _ref_arg(ref: str, ctx: _Ctx) -> R.Arg:
    try:
        atom = ctx.atoms.ref(ref)
    except TR.UnknownReference as exc:
        raise CompileError("unresolved_reference", str(exc)) from None
    except TR.Unreadable as exc:
        raise CompileError("unreadable_span", f"{ref}: {exc}") from None
    ctx.referenced.add(ref)
    if isinstance(atom, TR.MathSpan):
        ctx.functions |= set(atom.functions)
    typ = atom_type(atom)
    try:
        source = atom.python()
    except TR.NoPythonValue:
        source = None  # a congruence or divisibility has parts, no one value: an op reads `atom.parts`
    except TR.Unreadable as exc:
        raise CompileError("unreadable_span", f"{ref}: {exc}") from None
    name = ctx.names[int(ref[1:]) - 1] if ref.startswith("d") else None
    return R.Arg(typ, source, atom, name)


# ---------------------------------------------------------------- declared letters (`declare: letters=w`)


def _fresh_args(op: R.Op, ctx: _Ctx) -> tuple:
    """The `Symbol` args an op takes for its `fresh` roles: the lane's first len(op.fresh) declared letters."""
    if not op.fresh:
        return ()
    declared = ctx.atoms.declared
    if len(declared) < len(op.fresh):
        raise CompileError("undeclared_letter", f"{op.name} takes {len(op.fresh)} declared letter(s) for "
                           f"{', '.join(op.fresh)} (`declare: letters=...`); the lane declares {len(declared)}")
    return tuple(R.Arg(Type("Symbol"), letter.name, letter, None) for letter in declared[:len(op.fresh)])


def _declared_written(atoms: TR.Atoms) -> None:
    """A declared letter names an object the question does not name; one the question writes would be two objects
    under one name (STYLE §8.5 `declare: letters=`)."""
    written = {letter.name for letter in atoms.letters}
    clash = [letter.name for letter in atoms.declared if letter.name in written]
    if clash:
        raise CompileError("declared_letter_written", f"declared letter(s) {clash} are letters the question writes")


def declared_template(lane, body: str) -> str:
    """The declaration of the lane's declared letters that `body` names as sympy symbols, as a template line
    (`w = sympy.symbols('w')`), or "". An op lane has no program template; this line is its one fixed text, and
    L93 (`lane_spec.symbol_name_problems`) reads a name fixed by the template of a lane without letter slots as a
    lane-fixed name (the rule of 8.6's `t`). So a declared letter passes L93 and every other name is still a
    question letter. `Filled.template` of an op-lane program holds it."""
    declared = set(lane.declarations().get("letters", ()))
    used = [n for n in LS.symbol_names(body) if n in declared]
    return f"{', '.join(used)} = sympy.symbols({' '.join(used)!r})" if used else ""


# ---------------------------------------------------------------- prose expressions (`eN`, W-READ)

def prose_letters(atoms: TR.Atoms, referenced) -> list:
    """The letters of the prose expressions (`eN`) an op line references, in reference order, then first use.
    A prose expression writes its letters outside every `$...$` span, so they are not `question_letters`, which
    read the spans only and must not change for any draw (W-READ R3)."""
    out = []
    for ref in sorted((r for r in referenced if r.startswith("e")), key=lambda r: int(r[1:])):
        for name in atoms.ref(ref).symbols:
            if name not in out:
                out.append(name)
    return out


def prose_template(atoms: TR.Atoms, referenced, body: str) -> str:
    """The declaration of the referenced prose letters that `body` names as sympy symbols and that no `$...$`
    span writes, as a template line (`x = sympy.symbols('x')`), or "". It joins `Filled.template` as a declared
    letter's line does (`declared_template`), so L93 (`lane_spec.symbol_name_problems`) reads the name as fixed
    by the op lane: the compiler wrote it from the question's prose, and every other symbol is still a
    question letter."""
    prose = set(prose_letters(atoms, referenced)) - {letter.name for letter in atoms.letters}
    used = [n for n in LS.symbol_names(body) if n in prose]
    return f"{', '.join(used)} = sympy.symbols({' '.join(used)!r})" if used else ""


def fixed_template(lane, atoms: TR.Atoms, referenced, body: str) -> str:
    """`Filled.template` of an op-lane program: the lines of `declared_template` and `prose_template`, the only
    names an op lane fixes. The emitter (`_filled`) and the linter's record check (L93, `record_fixed_template`)
    both read it here, so they cannot disagree about a name."""
    return "\n".join(t for t in (declared_template(lane, body), prose_template(atoms, referenced, body)) if t)


def record_fixed_template(lane, question: str, body: str) -> str:
    """`fixed_template` for a record of an op lane, from its question: the references are those of the op lines
    that select the question (a record names no op line; one that two lines select gets the letters of both, all
    of them the question's own prose)."""
    atoms = TR.transcribe(question, **lane.declarations())
    referenced = {r for line in lane.op_lines if line.selects(question) for r in line.refs()}
    return fixed_template(lane, atoms, referenced, body)


# ---------------------------------------------------------------- the call tree

def _candidates(node: tuple, ctx: _Ctx) -> tuple:
    """(type, [_Cand]) for a call-tree node: a reference has one candidate;
    a call has one per applicable emitter and choice of its arguments'
    candidates, in emitter order (the variant order the draw key indexes)."""
    if node[0] == "ref":
        arg = _ref_arg(node[1], ctx)
        return arg.type, [(arg, _Cand((), arg.source or "", ()))]
    _, name, arg_nodes = node
    op = R.lookup(name)
    subs = [_candidates(a, ctx) for a in arg_nodes]
    types = tuple(t for t, _ in subs)
    op.check_args(types)
    rtype = op.result_of(types)
    fresh = _fresh_args(op, ctx)
    out, reasons = [], []
    for combo in itertools.product(*[c for _, c in subs]):
        args = [a for a, _ in combo]
        lines = tuple(ln for _, c in combo for ln in c.lines)
        keys = tuple(k for _, c in combo for k in c.keys)
        consumed = tuple(x for _, c in combo for x in c.consumed)
        loop = any(c.loop for _, c in combo)
        givens = given_numbers(op, args)
        for em in op.python_emitters:
            try:
                prog = em.build(*args, *fresh)
            except R.NotApplicable as exc:
                reasons.append(f"{name}/{em.key}: {exc}")
                continue
            out.append((R.Arg(rtype, prog.result, None, None),
                        _Cand(lines + tuple(prog.lines), prog.result, keys + (f"{name}/{em.key}",),
                              consumed + tuple(x for x in prog.consumed if x not in givens), loop or em.loop)))
    if not out:
        raise CompileError("no_emitter", "; ".join(reasons) or f"{name} has no emitter")
    return rtype, out


def given_numbers(op: R.Op, args: list) -> frozenset:
    """The numbers of the op's question-number arguments (`nN`) that are givens: every one whose parameter the
    op does not declare `determined`. An emitter's `Prog.consumed` never exempts one from L30 (W-OPFIX
    2026-11-07): the op line passed the number to the op, so the program writes it or drops a given. A number
    inside a span argument (the exponent 2 of `x^2 ≡ a`) is notation the call may assume, not a parameter."""
    free = {p for p, _ in op.determined}
    return frozenset(a.atom.merged for (p, _), a in zip(op.params, args)
                     if p not in free and isinstance(a.atom, TR.Number))


def _free_names(tree: ast.Module) -> list:
    """Names read and never bound, in first-use order (comprehension targets are bound)."""
    bound = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            bound.add(n.id)
    loads = sorted(((n.lineno, n.col_offset, n.id) for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)))
    out = []
    for _, _, name in loads:
        if name not in bound and name not in _MODULE_ROOTS and name not in _BUILTINS and name not in out:
            out.append(name)
    return out


def loop_problems(stmt: ast.stmt, bound) -> list:
    """The search loop an emitter that declares one may write (maintainer 2026-10-05, band 35 BFS; STYLE §4.3), as
    problems; [] when `stmt` has the form. The form: `while <expression>:` or `for <name> in <name>:`, no `else`,
    a body of one to three assignments (`=` with one name target, or an augmented assignment to a name), each to
    a name bound before the loop (`bound`): the loop updates the search's state and binds nothing new. So no
    `break`, `continue`, branch, nested loop or `print` inside it. One `for` target is the loop's own name."""
    out = []
    if isinstance(stmt, ast.While):
        own = set()
    elif isinstance(stmt, ast.For) and isinstance(stmt.target, ast.Name) and isinstance(stmt.iter, ast.Name):
        own = {stmt.target.id}
    else:
        return [f"statement {ast.unparse(stmt)[:60]!r} is not a search loop (`while <test>:` or `for <name> in <name>:`)"]
    if stmt.orelse:
        out.append("a search loop has no `else`")
    if not 1 <= len(stmt.body) <= 3:
        out.append(f"a search loop body holds one to three assignments, not {len(stmt.body)} statements")
    for s in stmt.body:
        if isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name):
            target = s.targets[0].id
        elif isinstance(s, ast.AugAssign) and isinstance(s.target, ast.Name):
            target = s.target.id
        else:
            out.append(f"{ast.unparse(s)[:60]!r} in a search loop is not an assignment to one name")
            continue
        if target not in bound or target in own:
            out.append(f"the search loop assigns {target!r}, which is not state bound before the loop")
    return out


def statement_problems(lines: tuple, result: str, loop: bool = False) -> list:
    """STYLE §4.3 as a property of what the emitters wrote (L23, L28): every
    statement is an assignment to a name or a tuple of names (no loop, branch,
    def or import); no name is assigned twice; a name bound to one target is
    read at least twice (else it is written where it is used), and each name
    unpacked from a tuple is read at least once. An emitter that declares a
    search loop (`loop`, `Emitter.loop`) may write one statement in the form
    `loop_problems` states; the loop updates names bound before it, which is
    not a second binding."""
    out, bound, single = [], [], []
    loops = 0
    for ln in lines:
        try:
            body = ast.parse(ln).body
        except SyntaxError as exc:
            return [f"statement {ln!r} does not parse: {exc.msg}"]
        for stmt in body:
            if loop and isinstance(stmt, (ast.While, ast.For)):
                loops += 1
                out += loop_problems(stmt, bound)
                if loops > 1:
                    out.append("an emitter writes at most one search loop")
                if isinstance(stmt, ast.For):
                    bound.append(stmt.target.id)
                continue
            if not (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], (ast.Name, ast.Tuple))
                    and all(isinstance(e, ast.Name) for e in getattr(stmt.targets[0], "elts", [stmt.targets[0]]))):
                out.append(f"statement {ast.unparse(stmt)[:60]!r} is not an assignment to names (STYLE §4.3, L23)")
                continue
            t = stmt.targets[0]
            names = [t.id] if isinstance(t, ast.Name) else [e.id for e in t.elts]
            bound += names
            if isinstance(t, ast.Name):
                single.append(t.id)
    # `_` is a tuple component the program does not read (STYLE §4.3, L28): never read, and it may repeat
    # (`s, _, g = sympy.gcdex(a, m)`); a single `_ = ...` is still a dead binding.
    unread = {"_"} - set(single)
    twice = sorted({n for n in bound if bound.count(n) > 1 and n not in unread})
    if twice:
        out.append(f"names {twice} are bound twice")
    try:
        tree = ast.parse("\n".join(list(lines) + [result]))
    except SyntaxError as exc:
        return out + [f"the result {result!r} does not parse: {exc.msg}"]
    reads = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)]
    for n in sorted(set(bound) - unread):
        need = 2 if n in single else 1
        if reads.count(n) < need:
            out.append(f"{n!r} is read {reads.count(n)} time(s): a name bound once is read at least twice, "
                       "else written where it is used (STYLE §4.3, L28)")
    return out


def assemble(cand: _Cand, rtype: Type, ctx: _Ctx) -> str:
    """The whole program: imports, the symbol declaration, the emitter's
    statements, the canonical print. A program that reads a question function
    letter is refused (`undefined_function`): `sympy.Function` is dropped."""
    if any("print(" in x for x in cand.lines + (cand.result,)):
        raise CompileError("emitter_prints", f"an emitter printed ({cand.keys}): the compiler prints, through the op's printer")
    problems = statement_problems(cand.lines, cand.result, cand.loop)
    if problems:
        raise CompileError("emitter_statement", f"{cand.keys}: " + "; ".join(problems))
    try:
        core = list(cand.lines) + [PR.print_statement(rtype, cand.result)]
        tree = ast.parse("\n".join(core))
    except PR.PrinterError as exc:
        raise CompileError("printer_error", f"{cand.keys}: {exc}") from None
    except SyntaxError as exc:
        raise CompileError("fill_error", f"the emitters {cand.keys} wrote a statement that does not parse: {exc.msg}") from None
    # N-45: a question's 0 or 1 in a general form leaves steps that do nothing; fold them out once, here, for
    # every emitter (the printer rule of N-41). A fold that drops another question number (`1 ** 2`) or leaves
    # a bare value (`print(4)`) makes the variant not applicable: another emitter serves, or the draw is a
    # named `no_emitter` reject. A product with 0 is not folded; the emitter steps aside (`_pfr_vieta`, `_at_inline`).
    folded_src, folded = NS.fold("\n".join(core), ctx.atoms.question)
    lost = NS.dropped_numbers(ctx.atoms.question, "\n".join(core), folded_src, folded) if folded else []
    if lost:
        raise R.NotApplicable(f"{cand.keys}: folding the question's {', '.join(folded)} drops its {', '.join(lost)} (N-45)")
    if folded and NS.computes_nothing(folded_src):
        raise R.NotApplicable(f"{cand.keys}: with the question's {', '.join(folded)} folded out it prints a bare value (N-45)")
    if folded:
        core = folded_src.split("\n")
        ctx.folded.update(folded)
    # A negative fraction or decimal is one literal, its sign inside (`sympy.Rational(-12, 11)`), written after
    # every sign decision of the emitters (`printer.fold_literal_signs`, W-RES).
    core = PR.fold_literal_signs("\n".join(core)).split("\n")
    tree = ast.parse("\n".join(core))
    letters = [letter.name for letter in ctx.atoms.letters + ctx.atoms.declared] + prose_letters(ctx.atoms, ctx.referenced)
    symbols = []
    for name in _free_names(tree):
        if name in ctx.functions:
            # Maintainer 2026-10-06: `sympy.Function` left the API manifest (its every host is a Lean-only band-14
            # stage). A function letter the question names has no Python declaration, so a program that reads it
            # is refused here, before any text is emitted; an op writes the function's body, never its letter.
            raise CompileError("undefined_function", f"the program reads the question's function letter {name!r}; "
                               "its one declaration, sympy.Function, left the API manifest (maintainer 2026-10-06): an "
                               "emitter writes the function's body, never the letter")
        if name not in letters:
            raise CompileError("ungrounded_name", f"the program reads {name!r}, which is no question letter, declared "
                               "letter, bound name or library name")
        symbols.append(name)
    decls = [f"{', '.join(symbols)} = sympy.symbols({' '.join(symbols)!r})"] if symbols else []
    body = "\n".join(decls + core)
    used = {n.id for n in ast.walk(ast.parse(body)) if isinstance(n, ast.Name)}
    imports = [_IMPORT_LINE[r] for r in _MODULE_ROOTS if r in used]
    return canonical_python("\n".join(imports + [body])).rstrip("\n")


# ---------------------------------------------------------------- lanes

def atoms_of(lane, question: str) -> TR.Atoms:
    return TR.transcribe(question, **lane.declarations())


def _grounding(ctx: _Ctx) -> None:
    for kind, code in (("structures", "ungrounded_structure"), ("formulas", "ungrounded_formula")):
        for atom in getattr(ctx.atoms, kind):
            if atom.ref not in ctx.referenced:
                raise CompileError(code, f"question {kind[:-1]} {atom.ref} {atom.text[:60]!r} is not referenced by the op line")


def _selected(lane, question: str) -> LS.OpLine:
    if not lane.is_op_lane:
        raise CompileError("not_op_lane", f"lane block {lane.key} has no `op:` line")
    line = LS.select_op(lane, question)
    if line is None:
        raise CompileError("unbound_template", "no `op:` line selects this question")
    return line


# `<head> <word> <value>`: a guess that ends by restating a value (`{1, 3} mod 4`).
_RESTATED = re.compile(r"(?P<head>.*\S)\s+(?P<word>[A-Za-z]+)\s+(?P<value>\S+)")


def _restated_read(op: R.Op, call: tuple, atoms: TR.Atoms, guess: str | None) -> str | None:
    """The `read:` line for a guess that restates one of the op's arguments after a word (`Op.restates`:
    16.1 answers `{1, 3} mod 4` with the modulus 4 of `square_roots_mod(m1, n3)`), or None. The line holds
    the guess's own spelling of the value as literal text, and only when that value is the argument's value, so
    `{1, 3} mod 5` never reads through it when the modulus is 4 (and every capture reaches the template, L88)."""
    if not op.restates or guess is None:
        return None
    m = _RESTATED.fullmatch(fold_dashes(guess).strip())
    if not m:
        return None
    params = [n for n, _ in op.params]
    for word, param in op.restates:
        node = call[2][params.index(param)]
        if m.group("word") != word or node[0] != "ref":  # a nested op's result is not text the question states
            continue
        try:
            stated = C.read_rational(m.group("value"))
            atom = atoms.ref(node[1])
        except (C.ValueError_, TR.Unreadable, TR.UnknownReference):
            continue
        if not isinstance(atom, TR.Number) or stated != atom.value:
            continue
        head = m.group("head")
        slot = "{$0}" if head.startswith("{") and head.endswith("}") else "[$0]" if head.startswith("[") and head.endswith("]") else "$0"
        return f"{slot} {word} {m.group('value')} => {slot}"
    return None


def _typing(lane, op_line: LS.OpLine, outcome: str, guess: str | None, atoms: TR.Atoms) -> tuple:
    """The lane's `type:` and `read:` (the DSL answer's format is the
    generator's), the op's comparator type where the lane states no `type:`.
    A guess that restates an argument of the op (`Op.restates`) reads through
    `_restated_read` when the type in force is the op's comparator type."""
    typ, read = LS.outcome_typing(lane, outcome, guess)
    op = R.lookup(op_line.call[1])
    in_force = typ if typ is not None else op.comparator
    restated = _restated_read(op, op_line.call, atoms, guess) if in_force == op.comparator else None
    return in_force, restated or read


def outcome_typing(lane, question: str, outcome: str, guess: str | None) -> tuple:
    """(type, read) the comparator uses for an op lane's outcome on this
    question: the lane's `type:` and `read:`, the comparator type of the op
    the question's `op:` line selects where the lane states no `type:`
    (STYLE §8.5: `type:` is optional in an op lane; `read:` stays a lane key),
    and the read of a restated argument (`_restated_read`). The one typing
    rule for op lanes, so the linter's per-record typing (L67) and admission
    (`compile_lane`) agree. Raises CompileError when no `op:` line selects
    the question."""
    if lane.get("tool") == "lean":
        return _lean(lane, question, guess).typing
    return _typing(lane, _selected(lane, question), outcome, guess, atoms_of(lane, question))


def _variants(lane, question: str) -> tuple:
    """(op line, [(program text, _Cand)], atoms, referenced): every applicable variant, in variant order, and the
    references the op line resolved."""
    line = _selected(lane, question)
    atoms = atoms_of(lane, question)
    _declared_written(atoms)
    ctx = _Ctx(atoms, structure_names(question, atoms))
    try:
        rtype, cands = _candidates(line.call, ctx)
    except R.OpError as exc:
        raise CompileError(exc.code, exc.detail) from None
    _grounding(ctx)
    out, reasons = [], []
    for _, c in cands:
        ctx.folded = set()
        try:
            body = assemble(c, rtype, ctx)
        except R.NotApplicable as exc:
            reasons.append(str(exc))
            continue
        out.append((body, dataclasses.replace(c, consumed=c.consumed + tuple(sorted(ctx.folded))) if ctx.folded else c))
    if not out:
        raise CompileError("no_emitter", "; ".join(reasons))
    return line, out, atoms, frozenset(ctx.referenced)


def _filled(lane, line: LS.OpLine, body: str, cand: _Cand, index: int, n: int, guess: str | None,
            atoms: TR.Atoms, referenced) -> LS.Filled:
    outcome = LS.outcome_of(lane, guess) if guess is not None else LS.VALUE_OUTCOME
    template = fixed_template(lane, atoms, referenced, body)
    return LS.Filled(body, outcome, line, lane.op_lines.index(line), 0, template,
                     alt=index, variant=index if n > 1 else -1)


def _lean(lane, question: str, guess: str | None) -> Compiled:
    """A Lean op lane (Spec 03 T-403): one statement per draw, no variants.
    The value comes from the guess, so a Lean op lane needs one."""
    from olympiad_data.tool_records.ops import lean as LL

    if guess is None:
        raise CompileError("no_guess", "a Lean op lane writes the value from the DSL answer")
    try:
        filled, typing, op = LL.compile_lean_lane(lane, question, guess)
    except LL.LeanBuildError as exc:
        raise CompileError(exc.code, exc.detail) from None
    return Compiled(filled, typing, frozenset(), op)


def compile_lane(lane, question: str, guess: str | None, key: LS.DrawKey | None = None) -> Compiled:
    """The program the op lane emits for this question: the variant the draw
    key picks among every applicable emitter combination (STYLE §8.4.3 `alt=`
    rule; one variant needs no key). A Lean op lane goes to `_lean`."""
    if lane.get("tool") == "lean":
        return _lean(lane, question, guess)
    line, progs, atoms, referenced = _variants(lane, question)
    if len(progs) > 1 and key is None:
        raise CompileError("no_draw_key", f"op line {line.text!r} has {len(progs)} program variants; the draw key picks one")
    i = key.variant(len(progs)) if len(progs) > 1 else 0
    body, cand = progs[i]
    f = _filled(lane, line, body, cand, i, len(progs), guess, atoms, referenced)
    return Compiled(f, _typing(lane, line, f.outcome, guess, atoms), frozenset(cand.consumed))


def fill_variants(lane, question: str, guess: str | None = None) -> list:
    """Every program the op lane can emit for this question, in variant
    order, as Compiled (the linter runs every one: L84, L85, L98). A Lean op
    lane has one."""
    if lane.get("tool") == "lean":
        return [_lean(lane, question, guess)]
    line, progs, atoms, referenced = _variants(lane, question)
    out = []
    for i, (body, cand) in enumerate(progs):
        f = _filled(lane, line, body, cand, i, len(progs), guess, atoms, referenced)
        out.append(Compiled(f, _typing(lane, line, f.outcome, guess, atoms), frozenset(cand.consumed)))
    return out


def static_problems(lane) -> list:
    """What an op lane gets wrong before any draw (lint L99): an op name the
    registry does not hold, a nested call whose result type does not fill
    the outer parameter, the wrong number of arguments, a reference whose kind
    can never fill its parameter (`v1` for an `Eq`). A Lean op lane is
    checked against `ops.lean.LEAN_OPS` (`lean_static_problems`)."""
    if lane.get("tool") == "lean":
        from olympiad_data.tool_records.ops import lean as LL

        return LL.lean_static_problems(lane)
    out = []
    fixed = {"v": Type("Symbol"), "f": Type("Formula")}
    for line in lane.op_lines:
        def walk(node):
            if node[0] == "ref":
                return fixed.get(node[1][0])
            try:
                op = R.lookup(node[1])
            except R.UnknownOp as exc:
                out.append(f"op line {line.text!r}: {exc.detail}")
                return None
            types = [walk(a) for a in node[2]]
            if len(types) != len(op.params):
                out.append(f"op line {line.text!r}: {op.name} takes {len(op.params)} argument(s), got {len(types)}")
                return None
            for i, ((pname, ptype), t) in enumerate(zip(op.params, types), start=1):
                if t is not None and not PR.accepts(ptype, t):
                    out.append(f"op line {line.text!r}: {op.name} argument {i} ({pname}) takes {ptype}, got {t}")
            if any(t is None for t in types) or callable(op.result_type):
                return None
            return op.result_type
        walk(line.call)
    return out


# ---------------------------------------------------------------- migrated family files

MIGRATED = re.compile(r"^Op lanes: migrated\b", re.M)


@lru_cache(maxsize=256)
def _migrated(path: str, mtime_ns: int) -> bool:  # noqa: ARG001  the mtime keys the cache
    text = Path(path).read_text()
    head = text.split("\n```", 1)[0]  # the family file header: the text before its first fenced block
    return bool(MIGRATED.search(head))


def file_migrated(path) -> bool:
    """Whether a family file's header marks it migrated (`Op lanes: migrated`,
    STYLE §8.5): every raw Python lane in it then states `why-raw:`."""
    p = Path(path)
    return _migrated(str(p.resolve()), p.stat().st_mtime_ns)


def raw_lane_problem(lane) -> str | None:
    """The refusal of a raw-template Python lane with no `why-raw:` in a
    migrated family file (Spec 03 §3.7), or None."""
    if lane.get("tool") != "python" or lane.is_op_lane or lane.get("why-raw"):
        return None
    # only a family FILE has a header to mark it migrated: a lane built in code has no path or a
    # made-up one, and a test may parse lanes under a directory path (test_dual_tool.py)
    if lane.path is None or not Path(lane.path).is_file() or not file_migrated(lane.path):
        return None
    return (f"{Path(lane.path).name} is marked `Op lanes: migrated`: a raw-template lane states `why-raw:` "
            "(the op it misses)")


@functools.lru_cache(maxsize=1)
def op_table_digest() -> str:
    """sha256 (16 hex) of what an op lane's program is a function of besides
    the lane block and the question: the source of the compiler, the printer,
    the transcriber, the canonical program printer (`canon_printer`, which
    writes the program text: N-149 moved 147 bodies), the no-op fold
    (`noop_steps`) and every registered op's module. Admission's
    `compiler_version` folds it in for op-lane rows. Cached: one value per
    process (the sources do not change under a running job)."""
    import hashlib
    import inspect
    import sys

    mods = {__name__, PR.__name__, TR.__name__, R.__name__, NS.__name__, canonical_python.__module__}
    mods |= {type(op).__module__ for op in R.all_ops()}
    mods |= {op.python_emitters[0].build.__module__ for op in R.all_ops()}
    blob = "\n".join(inspect.getsource(sys.modules[m]) for m in sorted(mods))
    return hashlib.sha256(blob.encode()).hexdigest()[:16]
