"""The Python API surface of tool records (STYLE.md v2.4 §4.2, lint L94).

`configs/api_surface/manifest.yaml` lists every public name of `sympy` (top
level), `math`, `itertools`, `fractions` and `decimal` (R-9, S3-DEC), the
`Fraction` and `Decimal` methods, the
members (methods and attributes) our programs read on library objects, and the
builtins a bucket names, each with `status: keep|drop`, a `reason`, a `bucket`
(`B1`..`B5` or `none`) and `min_shapes`. This module reads the manifest,
resolves what a program uses, checks a program against the manifest (L94) and
computes a program's shape (the unit of API coverage,
`scripts/trace_design/api_coverage.py`).

What a program uses (`uses`):

* a module name: every reference rooted at `sympy`, `math`, `itertools`,
  `Fraction` or `Decimal`, called or not (`sympy.pi` is a use). The name is the longest
  dotted prefix the manifest lists (`sympy.ntheory.modular.crt`), else the
  first name under the module (`sympy.foo`, which L94 then names);
* a member: every attribute read on anything that is not a module root
  (`expr.subs(...)`, `m.rref()`, `s.args`), named `.<attr>`; the receiver's
  type is not known from the text, so a member is keyed by its name;
* a builtin: a call of a builtin name (`pow(a, b, m)`), named
  `builtins.<name>`. L94 does not check builtins (§4.3 and L25 govern them);
  the manifest lists the ones a bucket teaches so coverage counts them.

The shape of a program (`program_shape`, STYLE v2.4 §4.2): its canonical
print (§4.1) after three replacements, so that two draws of one template
share a shape and only a different program structure makes a new one:
a numeral, with its sign, becomes `#`; a name that is not a module root or a
builtin becomes `n1`, `n2`, ... in first-use order; in a string literal each
numeral becomes `#`, and in the first argument of `sympy.symbols`/`sympy.Symbol`
each symbol name becomes its slot name. Other string text (a verdict label)
is kept. v2.6: a data literal, a set, list, tuple or dict display whose
leaves are all constants (`{'a', 'c'}`, `{('a', 'c')}`, `{'a': 1}`,
`(1, 4, 1)`), becomes `&`: it is what a structure slot `&k` or a run `##k`
fills, so its size and its names are the instance, not the program (one
35.11 template printed 292 shapes over 400 draws without this rule).
W-OPFIX (2026-11-07, after the Q-PY audit's skeleton key `shape3`): an
exact-number constructor of numerals (`Fraction(1, 4)`, `Decimal('2.50')`,
`sympy.Rational(-12, 11)`, `sympy.Integer(3)`) is a number, `#`, and a data
display may hold them (a rational matrix is `&`); an arithmetic expression
over numbers and program names (`x ** 2 + 5 * x + 6`, `7431 - 1451`, `n + 96`,
`-x`) is one token `E`, its names still taking their slots. The expression
is the instance the question writes, not the API use: without this rule one
`sympy.factor(<polynomial>)` template counted 31 shapes, `Decimal`
arithmetic 188 for 4 skeletons and `.charpoly` 13 for 1.
"""
from __future__ import annotations

import ast
import builtins
import functools
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MANIFEST = REPO / "configs/api_surface/manifest.yaml"
MODULES = ("decimal", "fractions", "itertools", "math", "sympy")  # STYLE §4.2 import table (decimal: R-9)
ROOTS = {"sympy": ("sympy",), "math": ("math",), "itertools": ("itertools",), "Fraction": ("fractions", "Fraction"),
         "Decimal": ("decimal", "Decimal")}
# The roots a program imports by name (`from fractions import Fraction`, `from decimal import Decimal`): the one
# name a program uses from its module (STYLE §4.2), so a bare `Decimal(...)` is a use of `decimal.Decimal`.
FROM_IMPORTS = {name: ".".join(path) for name, path in ROOTS.items() if len(path) == 2}
# The classes whose public members the manifest lists as `.name` (a member is keyed by its name: the receiver's
# type is not in the program text, so `.as_integer_ratio` of a Fraction and of a Decimal is one entry).
MEMBER_CLASSES = ("fractions.Fraction", "decimal.Decimal")
BUCKETS = frozenset({"B1", "B2", "B3", "B4", "B5", "none"})
STATUSES = frozenset({"keep", "drop"})
ENTRY_KEYS = frozenset({"name", "status", "reason", "bucket", "min_shapes"})
BUILTIN_NAMES = frozenset(n for n in dir(builtins) if not n.startswith("_"))
SYMBOL_CALLS = frozenset({"sympy.symbols", "sympy.Symbol"})


class ManifestError(Exception):
    """A manifest that does not parse or breaks its schema. Never swallowed."""


@dataclass(frozen=True)
class Entry:
    name: str
    status: str
    reason: str
    bucket: str
    min_shapes: int

    @property
    def kind(self) -> str:
        if self.name.startswith("."):
            return "member"
        if self.name.startswith("builtins."):
            return "builtin"
        return "module"


@dataclass(eq=False)
class Manifest:
    path: Path
    sympy_version: str
    groups: dict
    entries: dict = field(default_factory=dict)  # name -> Entry, in file order

    def keep(self) -> list:
        return [e for e in self.entries.values() if e.status == "keep"]

    def resolve(self, parts: tuple) -> tuple:
        """(module use name, [member names]) of a dotted reference rooted at a
        module, e.g. ('sympy', 'Interval', 'open') -> ('sympy.Interval',
        ['.open']): the longest prefix the manifest lists is the module name;
        the rest are members. With no listed prefix, the name is the first
        name under the module (`sympy.foo`) and the rest are members."""
        base = 2  # `sympy.X`, `math.X`, `itertools.X`, `fractions.Fraction`, `decimal.Decimal`
        for k in range(len(parts), base - 1, -1):
            name = ".".join(parts[:k])
            if name in self.entries:
                return name, ["." + a for a in parts[k:]]
        return ".".join(parts[:base]), ["." + a for a in parts[base:]]


@functools.lru_cache(maxsize=4)
def _load(path: str) -> Manifest:
    import yaml

    raw = yaml.safe_load(Path(path).read_text())
    if not isinstance(raw, dict) or not isinstance(raw.get("entries"), list):
        raise ManifestError(f"{path}: a mapping with an `entries:` list")
    groups = raw.get("groups") or {}
    if not isinstance(groups, dict):
        raise ManifestError(f"{path}: `groups:` is a mapping of rule group id to reason")
    man = Manifest(Path(path), str(raw.get("sympy_version", "")), groups)
    errors = []
    for i, e in enumerate(raw["entries"]):
        if not isinstance(e, dict) or set(e) != ENTRY_KEYS:
            errors.append(f"entry {i}: keys are exactly {sorted(ENTRY_KEYS)}: {e!r}")
            continue
        name, status, reason, bucket, mins = e["name"], e["status"], e["reason"], e["bucket"], e["min_shapes"]
        if not isinstance(name, str) or not name:
            errors.append(f"entry {i}: name {name!r}")
            continue
        if name in man.entries:
            errors.append(f"{name}: listed twice")
        if status not in STATUSES:
            errors.append(f"{name}: status {status!r} is not keep or drop")
        if not isinstance(reason, str) or not reason.strip():
            errors.append(f"{name}: no reason")
        if bucket not in BUCKETS:
            errors.append(f"{name}: bucket {bucket!r} is not one of {sorted(BUCKETS)}")
        if not isinstance(mins, int) or isinstance(mins, bool) or mins < 0:
            errors.append(f"{name}: min_shapes {mins!r} is not a count")
        elif status == "keep" and mins < 1:
            errors.append(f"{name}: a kept name needs min_shapes of at least 1")
        elif status == "drop" and mins != 0:
            errors.append(f"{name}: a dropped name has min_shapes 0")
        if status == "drop" and bucket != "none":
            errors.append(f"{name}: a dropped name has bucket none")
        if status == "drop" and isinstance(reason, str):
            gid = reason.split(":", 1)[0]
            if gid not in groups:
                errors.append(f"{name}: a drop reason starts with its rule group id (`<id>: ...`); {gid!r} is not in `groups:`")
        man.entries[name] = Entry(name, status, reason, bucket, mins)
    if errors:
        raise ManifestError(f"{path}: {len(errors)} schema error(s):\n" + "\n".join(errors[:40]))
    return man


def load_manifest(path: Path | str = MANIFEST) -> Manifest:
    return _load(str(Path(path).resolve()))


# ---------------------------------------------------------------- what a program uses

@dataclass(frozen=True)
class Use:
    name: str  # manifest key: `sympy.X`, `.member`, `builtins.pow`
    kind: str  # module, member, builtin
    call: bool
    line: int
    col: int


def _chain(node: ast.AST):
    """(root Name id, (attr, ...)) of an attribute chain rooted at a Name, else None."""
    attrs = []
    while isinstance(node, ast.Attribute):
        attrs.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        return node.id, tuple(reversed(attrs))
    return None


class _Uses(ast.NodeVisitor):
    def __init__(self, manifest: Manifest) -> None:
        self.man = manifest
        self.out: list = []
        self.funcs: set = set()  # id() of every Call.func

    def add(self, name: str, kind: str, node: ast.AST, call: bool) -> None:
        self.out.append(Use(name, kind, call, node.lineno, node.col_offset))

    def visit_Call(self, node: ast.Call) -> None:
        self.funcs.add(id(node.func))
        if isinstance(node.func, ast.Name) and node.func.id in BUILTIN_NAMES:
            self.add(f"builtins.{node.func.id}", "builtin", node.func, True)
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        ch = _chain(node)
        call = id(node) in self.funcs
        if ch is not None and ch[0] in ROOTS:
            parts = ROOTS[ch[0]] + ch[1]
            name, members = self.man.resolve(parts)
            self.add(name, "module", node, call and not members)
            for j, m in enumerate(members):
                self.add(m, "member", node, call and j == len(members) - 1)
            return
        if ch is not None:  # `x.subs`, `a.b.c`: every attribute is a member of a non-module object
            for j, a in enumerate(ch[1]):
                self.add("." + a, "member", node, call and j == len(ch[1]) - 1)
            return
        self.add("." + node.attr, "member", node, call)
        self.visit(node.value)

    def visit_Name(self, node: ast.Name) -> None:
        if node.id in FROM_IMPORTS:
            self.add(FROM_IMPORTS[node.id], "module", node, id(node) in self.funcs)


def uses(body: str, manifest: Manifest | None = None) -> list:
    """Every use of a module name, member or builtin call in the program, in
    source order."""
    v = _Uses(manifest or load_manifest())
    tree = ast.parse(body)
    for n in ast.walk(tree):  # mark call targets first: visit order reaches a func before its Call otherwise
        if isinstance(n, ast.Call):
            v.funcs.add(id(n.func))
    v.visit(tree)
    return sorted(v.out, key=lambda u: (u.line, u.col))


def l94_problems(body: str, manifest: Manifest | None = None) -> list:
    """L94 (STYLE v2.4 §4.2): the program uses only names the manifest keeps.
    Module names and members are checked, called or read; builtins are not
    (§4.3, L25). One message per offending name."""
    man = manifest or load_manifest()
    return list(_l94(body, man))


@functools.lru_cache(maxsize=1 << 16)
def _l94(body: str, man: Manifest) -> tuple:
    out, seen = [], set()
    for u in uses(body, man):
        if u.kind == "builtin" or u.name in seen:
            continue
        seen.add(u.name)
        e = man.entries.get(u.name)
        if e is None:
            out.append(f"`{u.name}` is not in the API manifest ({man.path.relative_to(REPO)})")
        elif e.status != "keep":
            out.append(f"`{u.name}` is dropped from the API surface ({e.reason})")
    return tuple(out)


# ---------------------------------------------------------------- program shape

_NUMERAL_IN_TEXT = re.compile(r"-?\d+(?:\.\d+)?")
_SYMBOL_SPLIT = re.compile(r"[\s,]+")


# W-OPFIX (2026-11-07): the exact-number constructors whose arguments are the instance, not the program.
_NUMBER_CTORS = frozenset({"Fraction", "Decimal", "sympy.Rational", "sympy.Integer"})


def _number_literal(node) -> bool:
    """W-OPFIX: a number written as a literal: a numeral (signed), or an exact-number constructor of numerals and
    strings (`Fraction(1, 4)`, `Decimal('2.50')`, `sympy.Rational(-12, 11)`, `sympy.Integer(3)`)."""
    if isinstance(node, ast.Constant):
        return not isinstance(node.value, bool) and isinstance(node.value, (int, float, str))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        return _number_literal(node.operand)
    if isinstance(node, ast.Call) and not node.keywords and _dotted(node.func) in _NUMBER_CTORS:
        return bool(node.args) and all(_number_literal(a) for a in node.args)
    return False


def _dotted(node) -> str:
    """`sympy.Rational` of an attribute chain rooted at a name, else ""."""
    ch = _chain(node)
    return ".".join((ch[0],) + ch[1]) if ch else ""


def _instance_expr(node) -> bool:
    """W-OPFIX: an arithmetic expression over literals and program names (`x ** 2 + 5 * x + 6`, `7431 - 1451`,
    `n + 96`, `Fraction(1, 2) + Fraction(3, 4)`): the expression the question writes, which the program
    transcribes. Its operators and size are the instance, not the API use, so it is one token `E`."""
    if _number_literal(node) or isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.Name):
        return node.id not in ROOTS
    if isinstance(node, ast.BinOp):
        return not isinstance(node.op, ast.MatMult) and _instance_expr(node.left) and _instance_expr(node.right)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        return _instance_expr(node.operand)
    return False


def _constant_data(node) -> bool:
    """A display whose leaves are all constants (a signed numeral counts; W-OPFIX: an exact-number constructor of
    numerals counts, so a rational matrix `[[sympy.Rational(1, 2), 3]]` is data)."""
    if isinstance(node, ast.Constant) or _number_literal(node):
        return True
    if isinstance(node, (ast.Set, ast.List, ast.Tuple)):
        return all(_constant_data(e) for e in node.elts)
    if isinstance(node, ast.Dict):
        return all(k is not None and _constant_data(k) and _constant_data(v) for k, v in zip(node.keys, node.values))
    return False


_FORMULA_VAR = re.compile(r"[A-Z]")


def _formula_node(node) -> bool:
    """v2.7: an expression a formula slot `~k` fills (`lane_spec.formula_ast`):
    names of one capital letter under `not`, `and`, `or`, `<=`, `==` and `!=`."""
    if isinstance(node, ast.Name):
        return bool(_FORMULA_VAR.fullmatch(node.id))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return _formula_node(node.operand)
    if isinstance(node, ast.BoolOp):
        return all(_formula_node(v) for v in node.values)
    if isinstance(node, ast.Compare):
        return (all(isinstance(o, (ast.LtE, ast.Eq, ast.NotEq)) for o in node.ops) and _formula_node(node.left)
                and all(_formula_node(c) for c in node.comparators))
    return False


class _Shape(ast.NodeTransformer):
    def __init__(self) -> None:
        self.slots: dict = {}

    def _display(self, node):
        """v2.6: a data literal is one token `&`, whatever its size and names."""
        if _constant_data(node):
            return ast.copy_location(ast.Name(id="&", ctx=ast.Load()), node)
        return self.generic_visit(node)

    visit_Set = visit_List = visit_Tuple = visit_Dict = _display

    def _formula(self, node):
        """v2.7: a propositional formula is one token `~`: its connectives and
        variables are the instance a `~k` slot fills, not the program."""
        if _formula_node(node):
            return ast.copy_location(ast.Name(id="~", ctx=ast.Load()), node)
        return self.generic_visit(node)

    visit_BoolOp = visit_Compare = _formula

    def slot(self, name: str) -> str:
        return self.slots.setdefault(name, f"n{len(self.slots) + 1}")

    def visit_BinOp(self, node: ast.BinOp):
        """W-OPFIX: an arithmetic expression over literals and names is one token `E`. Its names still take their
        slots (in first-use order), so a later use of the same name keeps its identity."""
        if _instance_expr(node):
            return self._expression(node)
        return self.generic_visit(node)

    def _expression(self, node):
        """The token `E` for an instance expression; its names take their slots in source order first."""
        names = [n for n in ast.walk(node) if isinstance(n, ast.Name) and n.id not in ROOTS and n.id not in BUILTIN_NAMES]
        for n in sorted(names, key=lambda n: (n.lineno, n.col_offset)):
            self.slot(n.id)
        return ast.copy_location(ast.Name(id="E", ctx=ast.Load()), node)

    def visit_Constant(self, node: ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return ast.copy_location(ast.Name(id="#", ctx=ast.Load()), node)
        if isinstance(node.value, str):
            return ast.copy_location(ast.Constant(_NUMERAL_IN_TEXT.sub("#", node.value)), node)
        return node

    def visit_UnaryOp(self, node: ast.UnaryOp):
        if isinstance(node.op, ast.Not):
            return self._formula(node)
        if (isinstance(node.op, (ast.USub, ast.UAdd)) and isinstance(node.operand, ast.Constant)
                and isinstance(node.operand.value, (int, float)) and not isinstance(node.operand.value, bool)):
            return ast.copy_location(ast.Name(id="#", ctx=ast.Load()), node)  # a numeral keeps its sign (§4.3)
        if isinstance(node.op, (ast.USub, ast.UAdd)) and _number_literal(node.operand):
            return ast.copy_location(ast.Name(id="#", ctx=ast.Load()), node)  # W-OPFIX: -Fraction(1, 2) is a number
        if isinstance(node.op, (ast.USub, ast.UAdd)) and _instance_expr(node):
            return self._expression(node)  # W-OPFIX: -(x + 1) and -x are expressions like x + 1
        return self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign):
        node.targets = [self.visit(t) for t in node.targets]  # the target is written first: its names take the first slots
        node.value = self.visit(node.value)
        return node

    def visit_Call(self, node: ast.Call):
        if _number_literal(node):  # W-OPFIX: Fraction(1, 4), Decimal('2.50'), sympy.Rational(3, 7) are numbers
            return ast.copy_location(ast.Name(id="#", ctx=ast.Load()), node)
        ch = _chain(node.func)
        dotted = ".".join(ROOTS[ch[0]] + ch[1]) if ch and ch[0] in ROOTS else ""
        node.func = self.visit(node.func)
        args, start = list(node.args), 0
        if dotted in SYMBOL_CALLS and args and isinstance(args[0], ast.Constant) and isinstance(args[0].value, str):
            new = args[0].value
            for t in [t for t in _SYMBOL_SPLIT.split(new) if t]:
                new = re.sub(rf"(?<!\w){re.escape(t)}(?!\w)", self.slot(t), new)
            args[0], start = ast.copy_location(ast.Constant(new), args[0]), 1
        node.args = args[:start] + [self.visit(a) for a in args[start:]]
        node.keywords = [self.visit(k) for k in node.keywords]
        return node

    def visit_Name(self, node: ast.Name):
        if node.id in ROOTS or node.id in BUILTIN_NAMES:
            return node
        return ast.copy_location(ast.Name(id=self.slot(node.id), ctx=node.ctx), node)

    def visit_comprehension(self, node: ast.comprehension):
        node.target = self.visit(node.target)
        node.iter = self.visit(node.iter)
        node.ifs = [self.visit(i) for i in node.ifs]
        return node


def program_shape(body: str) -> str:
    """The shape of a program (module docstring): the canonical print with
    numerals as `#` and names as slots in first-use order."""
    from olympiad_data.tool_records.canon_printer import CanonPrinter

    tree = _Shape().visit(ast.parse(body))
    return CanonPrinter().visit(ast.fix_missing_locations(tree))


# ---------------------------------------------------------------- the family files

def _probe_template(template: str) -> str:
    """A lane template with every slot replaced by a fixed stand-in, so its
    uses can be read without a question: numbers 1, operators +, letters x,
    structures ()."""
    from olympiad_data.tool_records import lane_spec as LS

    def one(m):
        g = m.groupdict()
        if g["op"]:
            return "+"
        if g["let"]:
            return "x"
        if g["struct"]:
            return "()"  # v2.6: a structure slot stands in as an empty tuple
        if g["formula"]:
            return "P"  # v2.7: a formula slot stands in as one variable
        return "1"

    return LS._SLOT.sub(one, template)


def family_uses(files: list | None = None, manifest: Manifest | None = None) -> dict:
    """{name: {"path:line", ...}} of every use in the Python records and Python
    lane templates of the family files (every alternative of every template,
    so a template no record shows still counts)."""
    from olympiad_data.tool_records import family as F
    from olympiad_data.tool_records import lane_spec as LS

    man = manifest or load_manifest()
    out: dict = {}
    for path in files if files is not None else F.family_files():
        path = Path(path)
        rel = path.relative_to(REPO) if path.is_absolute() and REPO in path.parents else path
        for b in F.fenced_blocks(path):
            bodies = []
            if b.info == "record":
                ex = F.parse_exemplar(b)
                if ex.tool == "python":
                    bodies.append(ex.body)
            elif b.info == "lane":
                lane = LS.parse_lane(path, b.line, b.text)
                if lane.get("tool") == "python":
                    bodies += [_probe_template(t) for t in LS.python_templates(lane.body)]
            for body in bodies:
                for u in uses(body, man):
                    out.setdefault(u.name, set()).add(f"{rel}:{b.line}")
    return out


_LIVE_NAMES = """
import decimal, fractions, itertools, json, math, sympy
out = {m.__name__: sorted(n for n in dir(m) if not n.startswith("_")) for m in (decimal, fractions, itertools, math, sympy)}
out["fractions.Fraction"] = sorted(n for n in dir(fractions.Fraction) if not n.startswith("_"))
out["decimal.Decimal"] = sorted(n for n in dir(decimal.Decimal) if not n.startswith("_"))
print(json.dumps(out))
"""


@functools.lru_cache(maxsize=1)
def live_public_names() -> dict:
    """{module: [public names]} of a fresh interpreter's modules: the names the
    manifest must list (sympy at top level; `Fraction`'s and `Decimal`'s public methods as
    members). A fresh process, because `dir(sympy)` grows with every submodule
    anything imported earlier (`sympy.physics` after a `signsimp`), which made
    the check depend on test order."""
    res = subprocess.run([sys.executable, "-c", _LIVE_NAMES], capture_output=True, text=True, check=True,
                         env={**os.environ, "CUDA_VISIBLE_DEVICES": "", "OMP_NUM_THREADS": "1"})
    return json.loads(res.stdout)


def required_names() -> list:
    """The manifest keys every public name maps to: `sympy.X`, `math.X`,
    `itertools.X`, `fractions.X`, `decimal.X`, and `.m` for each public member of `Fraction` and `Decimal`
    (one entry per name; a name both classes have is listed once)."""
    live = live_public_names()
    names = [f"{mod}.{n}" for mod in MODULES for n in live[mod]]
    members = sorted({n for cls in MEMBER_CLASSES for n in live[cls]})
    names += [f".{n}" for n in members]
    return names


def check_manifest(manifest: Manifest | None = None, files: list | None = None) -> list:
    """Every problem of the manifest as a line: a public name with no entry,
    a sympy version other than the running one, and a name the family files
    use that is not kept (every use, in records and lane templates)."""
    import sympy

    man = manifest or load_manifest()
    problems = []
    if man.sympy_version != sympy.__version__:
        problems.append(f"sympy_version {man.sympy_version!r} but the venv runs sympy {sympy.__version__}: the public names may differ")
    for name in required_names():
        if name not in man.entries:
            problems.append(f"public name {name} has no manifest entry")
    for name, where in sorted(family_uses(files, man).items()):
        e = man.entries.get(name)
        if name.startswith("builtins.") and e is None:
            continue  # builtins are listed only when a bucket teaches one (L94 does not check them)
        if e is None or e.status != "keep":
            state = "not listed" if e is None else f"drop ({e.reason})"
            problems.append(f"{name} is used by the family files ({sorted(where)[0]} and {len(where) - 1} more) but is {state}")
    return problems
