"""Discrete ops (Spec 03 §3.3, task T-305): finite sets, maps, graphs, formulas, tables.

| op | question (stage) | emitters |
|---|---|---|
| `set_ops(L, R)` | the union, intersection and difference of two finite sets (35.1) | operators; methods |
| `is_total_map(dom, cod, f)` | is the finite map f total from dom to cod (35.3) | each value in cod; the image a subset of cod |
| `graph_degrees_connected(V, E)` | vertex degrees and connectivity (35.11) | BFS by levels; BFS over a list queue |
| `formula_equiv(phi, psi)` | do two propositional formulas agree on every row (34.3) | one (the truth table) |
| `group_table_audit(n, T)` | does an n x n table define a group on Z_n (38.3) | one (the axioms in order) |
| `mst_weight(E)` | the weight of a minimum spanning tree (74.15 sibling form) | edge triples; a weight map |

Every argument is a question structure (`dN`, STYLE v2.6) or formula (`fN`, v2.7); names are `str` and a verdict
prints the label the lane's DSL answer writes (maintainer R-4, 2026-09-30: the v2.6 defaults), except in band 35: a yes/no
verdict there prints the real boolean, `True` or `False` (maintainer 2026-10-05), and the lane's `read:` lines map the DSL's
`total_map`/`not_total_map` and `true`/`false` to it (DESIGN-GUIDE N-29: the comparison is already a bool). A structure
the program reads twice is bound once, under the question's name for it (`L`, `f`, `V`, `T`) or the op's fixed name;
a program-internal name never equals one of those (`registry.fresh`).

Where this module departs from op-table.md §2.5:
- `set_ops` writes the table's two shapes; the methods `.union` and `.difference` are kept in the API manifest
  beside `.intersection` for it (W-DS needs/01).
- `is_total_map` takes no label arguments (an op line holds no literal) and writes the raw 35.3 lane's two shapes,
  `all(f[x] in cod for x in f)` and `{f[x] for x in f} <= cod`: the table's shapes read `.values()` and
  `.keys()`, which the manifest does not keep. Since 2026-10-05 it prints the condition itself (a bool), not a
  conditional expression over the two labels.
- `graph_degrees_connected` decides connectivity by breadth-first search from the least vertex (maintainer 2026-10-05:
  "a short, readable loop a strong Python user writes"), which overturns DESIGN-GUIDE N-12 for this op: the two
  emitters declare their search loop (`Emitter.loop`, STYLE §4.3). The cut definition the op wrote before
  (`itertools.combinations` over every vertex subset) is now its reference oracle, the route no emitter takes.
- `formula_equiv` prints the count of true rows of phi when the formulas agree (`('equivalent', 4)` means 4 true
  rows; 34.3 answers `equivalent,trues=N`), not the row count the table's draft printed. It runs over the letters
  the two formulas use, and steps aside when they use one letter: 34.3's answer counts the rows of P and Q, which
  such a question does not state (40 of 400 draws, a question defect).
- `group_table_audit` and `mst_weight` are new (T-305). No lane uses `mst_weight` yet: 74.15 writes its edges as
  `2-3:9;3-4:17`, which no reader reads; the op serves the bracket form `E=[(2,3,9),...]` that HARD-4-DESIGN
  proposes for the sibling.
- 34.3 (`formula_equiv`) and 38.3 (`group_table_audit`) answer in an order the question does not state (D-40,
  D-41, ruling R-2 open); the ops reproduce the raw lanes' order, and no lane is migrated onto them here.
"""
from __future__ import annotations

import itertools
import random

import sympy

from olympiad_data.core import boolean_expr as BE
from olympiad_data.tool_records.ops.printer import Type
from olympiad_data.tool_records.ops.registry import (
    ArgumentTypeError,
    Case,
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    expr,
    fresh,
    register,
)

INT = Type("Int")
LABEL = Type("Label")
BOOL = Type("Bool")


# ---------------------------------------------------------------- structure helpers


def _leaf(node: tuple):
    """A structure atom as its Python value: a name is a `str`, an integer an `int`, a fraction or decimal an exact
    `sympy.Rational` (the fill table's types, STYLE §8.4.2)."""
    _, kind, text = node
    if kind == "name":
        return text
    text = text.replace("−", "-")
    return sympy.Rational(text) if ("/" in text or "." in text) else int(text)


def _value(node: tuple):
    """A structure node as a Python value, the question's order kept: a `[...]` is a list, a `(...)` a tuple, a map a
    list of (key, value) pairs. The reference oracles read this, never the program text."""
    if node[0] == "atom":
        return _leaf(node)
    _, op, is_map, items = node
    if is_map:
        return [(_value(k), _value(v)) for k, v in items]
    vals = [_value(x) for x in items]
    return tuple(vals) if op == "(" else vals


def _element(t: Type) -> Type:
    """The element type of a `Structure[Set[X]]` or `Structure[List[X]]` argument."""
    return t.args[0].args[0]


def _name(arg, default: str) -> str:
    return arg.name or default


def _two_names(a, b, da: str, db: str) -> tuple:
    """The question's names for two structures, or the op's fixed names when it gives none or one name twice."""
    x, y = _name(a, da), _name(b, db)
    return (da, db) if x == y else (x, y)


# The lead phrases the band-35 generators write before the data (seeds 1-400).
_LEADS_35 = ("Here", "Inputs:", "Given", "Data:", "Values:", "Setup:", "Use the stated carrier:", "Check:")


# ---------------------------------------------------------------- set_ops (35.1)


def _set_operators(L, R) -> Prog:
    """Each set is read three times, so each is bound once (STYLE §4.3)."""
    a, b = _two_names(L, R, "L", "R")
    return Prog((f"{a} = {L.py}", f"{b} = {R.py}"), f"({a} | {b}, {a} & {b}, {a} - {b})")


def _set_methods(L, R) -> Prog:
    """The method spellings: `L.union(R)`, `L.intersection(R)`, `L.difference(R)`."""
    a, b = _two_names(L, R, "L", "R")
    return Prog((f"{a} = {L.py}", f"{b} = {R.py}"), f"({a}.union({b}), {a}.intersection({b}), {a}.difference({b}))")


def _set_ops_type(lt: Type, rt: Type) -> Type:
    el, er = _element(lt), _element(rt)
    if "Any" not in {el.name, er.name} and el != er:
        raise ArgumentTypeError(f"set_ops takes two sets of one element type, got {el} and {er}")
    elem = er if el.name == "Any" else el
    s = Type("Set", (elem,))
    return Type("Tuple", (s, s, s))


def _set_ops_reference(L, R) -> str:
    """By membership over the sorted elements the two lists hold (no set operator): three sorted lists of names, or
    three `{...}` displays of numbers in ascending order (the print of `sympy.FiniteSet`)."""
    left, right = _value(L.atom.node), _value(R.atom.node)
    every = sorted(dict.fromkeys(left + right))
    parts = ([x for x in every if x in left or x in right], [x for x in every if x in left and x in right],
             [x for x in every if x in left and x not in right])
    if all(isinstance(x, str) for x in every):
        return str(parts)
    return "(" + ", ".join("{" + ", ".join(map(str, p)) + "}" if p else "EmptySet" for p in parts) + ")"


def _set_ops_parity(rng: random.Random) -> tuple:
    """35.1's range (seeds 1-400): each set holds 2 to 4 of the names a-e, in the generator's question frames."""
    left = sorted(rng.sample("abcde", rng.randint(2, 4)))
    right = sorted(rng.sample("abcde", rng.randint(2, 4)))
    data = f"L=[{','.join(left)}], R=[{','.join(right)}]."
    head = rng.choice(("", "Certify by enumeration. ", "set operations. ", "Enumerate the finite structure. ",
                       "Task (set operations): ", "Degenerate set operations: ", "Edge case — "))
    if rng.random() < 0.1:
        return f"Decide this set operations. Values: {data}", "set_ops(d1, d2)"
    return (f"{head}Compute the union, intersection, and difference of the finite sets. {rng.choice(_LEADS_35)} {data}",
            "set_ops(d1, d2)")


@register
def set_ops() -> Op:
    return Op(
        name="set_ops",
        params=(("L", T("Structure[Set[Any]]")), ("R", T("Structure[Set[Any]]"))),
        result_type=_set_ops_type,
        python_emitters=(Emitter("L | R, L & R, L - R", _set_operators), Emitter("L.union(R), ...", _set_methods)),
        comparator="record",
        why="the union, intersection and difference of two finite sets the question states; asked by "
            "`union`, `intersection`, `difference` of `the finite sets`: by the set operators or the set methods",
        words=("union", "intersection", "difference", "the finite sets"),
        parity=_set_ops_parity,
        reference=_set_ops_reference,
        module="discrete",
    )


# ---------------------------------------------------------------- is_total_map (35.3)


def _total_map_names(f) -> tuple:
    """(map name, key variable): the question's name for f, and `x` unless the map is called `x`."""
    m = _name(f, "f")
    (x,) = fresh({m}, "x")
    return m, x


def _total_each_value(dom, cod, f) -> Prog:
    m, x = _total_map_names(f)
    return Prog((f"{m} = {f.py}",), expr(f"set({m}) == {dom.py} and all({m}[{x}] in {cod.py} for {x} in {m})"))


def _total_image(dom, cod, f) -> Prog:
    m, x = _total_map_names(f)
    return Prog((f"{m} = {f.py}",), expr(f"set({m}) == {dom.py} and {{{m}[{x}] for {x} in {m}}} <= {cod.py}"))


def _total_map_reference(dom, cod, f) -> str:
    """Element by element over the domain: every element has exactly one entry, no entry lies outside the domain,
    and each entry's value is in the codomain."""
    d, c, pairs = _value(dom.atom.node), _value(cod.atom.node), _value(f.atom.node)
    keys = [k for k, _ in pairs]
    defined = all(keys.count(x) == 1 for x in d) and all(k in d for k in keys)
    into = all(v in c for _, v in pairs)
    return str(defined and into)


def _total_map_parity(rng: random.Random) -> Case:
    """35.3's range: dom is 2 or 3 of a-e, cod [0,1] or [0,1,2], f defined on all of dom or on all but one element,
    every value in cod (seeds 1-400: 202 total, 198 not; no draw has a value outside cod or a key outside dom)."""
    dom = sorted(rng.sample("abcde", rng.choice((2, 3))))
    cod = [0, 1] if rng.random() < 0.5 else [0, 1, 2]
    keys = dom if rng.random() < 0.5 else sorted(rng.sample(dom, len(dom) - 1))
    f = ",".join(f"{k}↦{rng.choice(cod)}" for k in keys)
    data = f"dom=[{','.join(dom)}], cod=[{','.join(map(str, cod))}], f=({f})."
    head = rng.choice(("", "Task (functions as finite maps): ", "Enumerate the finite structure. ",
                       "functions as finite maps. ", "Certify by enumeration. ", "Edge case — "))
    if rng.random() < 0.1:
        return Case(f"Decide this functions as finite maps. Values: {data}", "is_total_map(d1, d2, d3)")
    return Case(f"{head}Is f a total map dom→cod? {rng.choice(_LEADS_35)} {data}", "is_total_map(d1, d2, d3)")


@register
def is_total_map() -> Op:
    return Op(
        name="is_total_map",
        params=(("dom", T("Structure[Set[Any]]")), ("cod", T("Structure[Set[Any]]")), ("f", T("Structure[Dict[Any, Any]]"))),
        result_type=BOOL,
        python_emitters=(Emitter("keys equal dom, every value in cod", _total_each_value),
                         Emitter("keys equal dom, the image a subset of cod", _total_image)),
        comparator="record",
        why="whether a finite map is a `total map` from dom to cod (`is f a total map`): its keys are dom and every "
            "value is in cod, by each value or by the image as a set; prints the bool (maintainer 2026-10-05), which the "
            "lane's `read:` lines map to the 35.3 labels",
        words=("total map", "is f a total map"),
        parity=_total_map_parity,
        reference=_total_map_reference,
        module="discrete",
    )


# ---------------------------------------------------------------- graph_degrees_connected (35.11)


def _graph_type(vt: Type, et: Type) -> Type:
    return Type("Tuple", (Type("Dict", (_element(vt), INT)), BOOL))


def _degrees(v_name: str, e_name: str) -> str:
    """The degree of v is the number of edges that hold it (the generator's graphs have no loops); the printer
    builds the dict over `sorted(V)` (L98, DESIGN-GUIDE N-2)."""
    v, uv = fresh({v_name, e_name}, "v", "uv")
    return f"{{{v}: sum({v} in {uv} for {uv} in {e_name}) for {v} in {v_name}}}"


def _bfs_levels(V, E) -> Prog:
    """Breadth-first search by levels from the least vertex: each level is the far end of every edge with one end in
    the level before, less the vertices already seen; the graph is connected when the search sees every vertex."""
    a, b = _two_names(V, E, "V", "E")
    seen, level, u, w = fresh({a, b}, "seen", "level", "u", "w")
    step = (f"while {level}:\n    {seen} |= {level}\n"
            f"    {level} = ({{{w} for {u}, {w} in {b} if {u} in {level}}} | {{{u} for {u}, {w} in {b} if {w} in {level}}}) - {seen}")
    return Prog((f"{a} = {V.py}", f"{b} = {E.py}", f"{seen} = set()", f"{level} = {{min({a})}}", step),
                f"({_degrees(a, b)}, {seen} == {a})")


def _bfs_queue(V, E) -> Prog:
    """Breadth-first search over a list used as the queue: the loop visits each vertex in the order it was found and
    appends its unseen neighbours; the graph is connected when the queue holds every vertex."""
    a, b = _two_names(V, E, "V", "E")
    queue, u, w = fresh({a, b}, "queue", "u", "w")
    step = (f"for {u} in {queue}:\n"
            f"    {queue} += [{w} for {w} in {a} if {w} not in {queue} and (({u}, {w}) in {b} or ({w}, {u}) in {b})]")
    return Prog((f"{a} = {V.py}", f"{b} = {E.py}", f"{queue} = [min({a})]", step),
                f"({_degrees(a, b)}, set({queue}) == {a})")


def _graph_reference(V, E) -> str:
    """Degrees by counting edge ends; connectivity by the cut definition (every nonempty proper vertex subset has an
    edge with exactly one end in it), the route no emitter takes."""
    verts, edges = _value(V.atom.node), [tuple(e) for e in _value(E.atom.node)]
    degrees = {x: sum(e.count(x) for e in edges) for x in sorted(verts)}
    connected = all(any((e[0] in S) != (e[1] in S) for e in edges)
                    for r in range(1, len(verts)) for S in itertools.combinations(verts, r))
    return str((degrees, connected))


def _graph_parity(rng: random.Random) -> Case:
    """35.11's range: 3 or 4 vertices of a-e, 1 to 6 edges between distinct vertices (no loops), written in a
    random order (seeds 1-400: 261 connected, 139 not)."""
    verts = sorted(rng.sample("abcde", rng.choice((3, 4))))
    pairs = list(itertools.combinations(verts, 2))
    edges = rng.sample(pairs, rng.randint(1, len(pairs)))
    edges = [e if rng.random() < 0.7 else e[::-1] for e in edges]
    data = f"V=[{','.join(verts)}], E=[{','.join(f'({u},{w})' for u, w in edges)}]."
    head = rng.choice(("", "Certify by enumeration. ", "Enumerate the finite structure. ", "Task (graph basics): ",
                       "graph basics. ", "Degenerate graph basics: ", "Edge case — "))
    return Case(f"{head}Compute vertex degrees and decide connectivity. {rng.choice(_LEADS_35)} {data}",
                "graph_degrees_connected(d1, d2)")


@register
def graph_degrees_connected() -> Op:
    return Op(
        name="graph_degrees_connected",
        params=(("V", T("Structure[Set[Any]]")), ("E", T("Structure[Set[Tuple[Any, Any]]]"))),
        result_type=_graph_type,
        python_emitters=(Emitter("degrees by edge count; BFS by levels from the least vertex", _bfs_levels, loop=True),
                         Emitter("degrees by edge count; BFS over a list queue", _bfs_queue, loop=True)),
        comparator="record",
        why="`vertex degrees` and `connectivity` of a finite graph: each degree is an edge count, and connectivity is "
            "a breadth-first search from the least vertex (maintainer 2026-10-05), by levels of sets or over a list "
            "queue; prints the degree map and the bool `True`/`False`",
        words=("vertex degrees", "connectivity"),
        parity=_graph_parity,
        reference=_graph_reference,
        module="discrete",
    )


# ---------------------------------------------------------------- formula_equiv (34.3)


def _formula_letters(*nodes) -> list:
    out = set()

    def walk(n):
        if n[0] == "var":
            out.add(n[1])
        else:
            for a in n[1:]:
                walk(a)
    for n in nodes:
        walk(n)
    return sorted(out)


def _truth_table(phi, psi) -> Prog:
    """Each row is the assignment and the values of both formulas, in the order of itertools.product over the
    formulas' letters (A..Z); the print is the verdict with the count of true rows of phi, or the mismatch count and
    the first mismatching row."""
    names = _formula_letters(phi.atom.node, psi.atom.node)
    if len(names) < 2:
        raise NotApplicable(f"the formulas use one letter ({names[0]}); the 34.3 answer counts the rows of P and Q, "
                            "which the question does not state")
    row = ", ".join(names)
    rows = f"[(({row}), {phi.py}, {psi.py}) for {row} in itertools.product((0, 1), repeat={len(names)})]"
    return Prog((f"rows = {rows}", "mismatches = [w for w, a, b in rows if a != b]"),
                "('equivalent', sum(a for w, a, b in rows)) if mismatches == [] else "
                "('not_equivalent', len(mismatches), mismatches[0])")


def _formula_reference(phi, psi) -> str:
    """The generator's own evaluator (`core.boolean_expr`) on the question's formula text, not the Python print."""
    names = tuple(_formula_letters(phi.atom.node, psi.atom.node))
    if len(names) < 2:
        raise NotApplicable("one letter")
    a, b = BE.parse_expr(phi.atom.text), BE.parse_expr(psi.atom.text)
    rows = [(tuple(int(v[n]) for n in names), BE.eval_expr(a, v), BE.eval_expr(b, v)) for v in BE.assignments(names)]
    bad = [w for w, x, y in rows if x != y]
    return str(("equivalent", sum(x for _, x, _ in rows)) if not bad else ("not_equivalent", len(bad), bad[0]))


_CONNECTIVES = ("&", "|", "^", "->")


def _random_formula(rng: random.Random, depth: int) -> str:
    if depth == 0 or rng.random() < 0.25:
        v = rng.choice("PQ")
        return f"!{v}" if rng.random() < 0.4 else v
    out = f"({_random_formula(rng, depth - 1)}{rng.choice(_CONNECTIVES)}{_random_formula(rng, depth - 1)})"
    return f"!{out}" if rng.random() < 0.1 else out


def _formula_parity(rng: random.Random) -> Case:
    """34.3's range: phi = (A->B) with A, B formulas over P and Q of depth up to 2; psi is its converse, inverse,
    contrapositive or material form, in the question frames of 34.3."""
    while True:
        a, b = _random_formula(rng, 2), _random_formula(rng, 2)
        if len(_letters_of(a + b)) == 2:
            break
    kind = rng.choice(("converse", "inverse", "contrapositive", "material"))
    psi = {"converse": f"({b}->{a})", "inverse": f"(!{a}->!{b})", "contrapositive": f"(!{b}->!{a})",
           "material": f"(!{a}|{b})"}[kind]
    data = f"φ=({a}->{b}), ψ={psi} ({kind})."
    head = rng.choice(("", "Work the truth table. ", "Task (implication variants): ", "implication variants. ",
                       "Certify exactly. ", "Edge case — "))
    lead = rng.choice(("Here", "Data:", "Setup:", "Given", "Inputs:", "Use the stated data:", "Check:"))
    return Case(f"{head}Is ψ the {kind} of φ, and is it equivalent (φ≡ψ)? {lead} {data}", "formula_equiv(f1, f2)")


def _letters_of(text: str) -> set:
    return {c for c in text if c in "PQ"}


@register
def formula_equiv() -> Op:
    return Op(
        name="formula_equiv",
        params=(("phi", T("Formula")), ("psi", T("Formula"))),
        result_type=LABEL,
        python_emitters=(Emitter("truth table over itertools.product", _truth_table),),
        comparator="record",
        why="whether two propositional formulas are `equivalent` (`φ≡ψ`): their truth tables agree on every row of "
            "itertools.product over their letters; prints the true rows of φ or the mismatches and the first one "
            "(34.3's answer). One emitter: sympy.logic is dropped in the API manifest",
        words=("equivalent", "φ≡ψ"),
        parity=_formula_parity,
        reference=_formula_reference,
        module="discrete",
    )


# ---------------------------------------------------------------- group_table_audit (38.3)


def _table(T_) -> list:
    """The rows of the table (the parameter type `Structure[List[...]]` admits only a list of bracket rows)."""
    return _value(T_.atom.node)


def _group_audit(n, T_) -> Prog:
    """The four group axioms on Z_n in the 38.3 order (closure, identity, inverse, associativity), each by its
    definition over itertools.product; the first that fails prints with its least witness."""
    rows, size = _table(T_), n.atom.value
    if not (size.is_Integer and len(rows) == int(size) and all(len(r) == int(size) for r in rows)):
        raise NotApplicable(f"the table is not {n.atom.text} x {n.atom.text}")
    t = _name(T_, "T")
    z, a, b, c, e, x, y = fresh({t}, "Z", "a", "b", "c", "e", "x", "y")
    lines = (f"{t} = {T_.ordered()}", f"{z} = range({n.py})",
             f"outside = [({a}, {b}) for {a}, {b} in itertools.product({z}, repeat=2) if {t}[{a}][{b}] not in {z}]",
             f"ids = [{e} for {e} in {z} if all({t}[{e}][{x}] == {x} == {t}[{x}][{e}] for {x} in {z})]",
             f"noinv = [{x} for {x} in {z} if not any({t}[{x}][{y}] == {t}[{y}][{x}] in ids for {y} in {z})]")
    result = (f"('fails:closure', outside[0]) if outside else 'fails:identity' if ids == [] else "
              f"('fails:inverse', noinv[0]) if noinv else next((('fails:assoc', ({a}, {b}, {c})) for {a}, {b}, {c} in "
              f"itertools.product({z}, repeat=3) if {t}[{t}[{a}][{b}]][{c}] != {t}[{a}][{t}[{b}][{c}]]), "
              f"('group', len({z})))")
    return Prog(lines, result)


def _audit(tab: list, size: int):
    """The 38.3 verdict of a table by nested loops in the axiom order, a search with early exits (not the emitter's
    comprehensions)."""
    Z = range(size)
    for a in Z:
        for b in Z:
            if tab[a][b] not in Z:
                return ("fails:closure", (a, b))
    ids = [e for e in Z if all(tab[e][x] == x and tab[x][e] == x for x in Z)]
    if not ids:
        return "fails:identity"
    for x in Z:
        if not any(tab[x][y] == tab[y][x] and tab[x][y] in ids for y in Z):
            return ("fails:inverse", x)
    for a in Z:
        for b in Z:
            for c in Z:
                if tab[tab[a][b]][c] != tab[a][tab[b][c]]:
                    return ("fails:assoc", (a, b, c))
    return ("group", size)


def _group_reference(n, T_) -> str:
    return str(_audit(_table(T_), int(n.atom.value)))


def _group_parity(rng: random.Random) -> Case:
    """38.3's range: Z_3 to Z_5, the addition table mod n, and on 40% of draws one entry changed to a value in 0..n
    (n lies outside the carrier) such that some axiom fails; never the identity, which no draw of seeds 1-400 fails
    (250 groups, 90 associativity, 33 inverse, 27 closure failures)."""
    n = rng.choice((3, 4, 5))
    while True:
        tab = [[(i + j) % n for j in range(n)] for i in range(n)]
        if rng.random() < 0.4:
            tab[rng.randrange(n)][rng.randrange(n)] = rng.randint(0, n)
        verdict = _audit(tab, n)
        if verdict != "fails:identity" and (verdict[0] == "group") == (tab == [[(i + j) % n for j in range(n)] for i in range(n)]):
            break
    data = f"Z_{n}, T=[{','.join('[' + ','.join(map(str, r)) + ']' for r in tab)}]."
    head = rng.choice(("", "Finite group task. ", "Compute exactly. ", "Associativity Audit. ",
                       "Task (associativity Audit): ", "Work the finite case. ", "Edge case — "))
    lead = rng.choice(("Here", "Inputs:", "Values:", "Given", "Data:", "Setup:", "Use the stated data:", "Check:"))
    return Case(f"{head}Does the table T define a group on the stated carrier? {lead} {data}", "group_table_audit(n1, d1)")


@register
def group_table_audit() -> Op:
    return Op(
        name="group_table_audit",
        params=(("n", T("Int")), ("T", T("Structure[List[Any]]"))),
        result_type=LABEL,
        python_emitters=(Emitter("axioms in order over itertools.product", _group_audit),),
        comparator="record",
        why="whether a table does `define a group` on Z_n (`does the table`): closure, identity, inverse and "
            "associativity by their definitions, the first failure with its least witness (38.3's order, D-41). "
            "One emitter: each axiom has one comprehension form",
        words=("define a group", "does the table"),
        parity=_group_parity,
        reference=_group_reference,
        module="discrete",
    )


# ---------------------------------------------------------------- mst_weight (74.15 sibling form)


def _spanning(E) -> None:
    """A graph with no spanning tree (not connected) has no minimum; `min` of nothing raises, so no emitter applies."""
    edges = _value(E.atom.node)
    seen, todo = set(), [edges[0][0]]
    while todo:
        x = todo.pop()
        if x not in seen:
            seen.add(x)
            todo += [y for u, v, _ in edges if x in (u, v) for y in (u, v)]
    if seen != {x for u, v, _ in edges for x in (u, v)}:
        raise NotApplicable("the graph is not connected: it has no spanning tree")


def _mst_triples(E) -> Prog:
    """The set of (u, v, weight) triples; a spanning tree is |V| - 1 edges that cross every cut."""
    _spanning(E)
    e = _name(E, "E")
    v_, t, u, v, w, x, s, r = fresh({e}, "V", "T", "u", "v", "w", "x", "S", "r")
    tree = (f"all(any(({u} in {s}) != ({v} in {s}) for {u}, {v}, {w} in {t}) for {r} in range(1, len({v_})) "
            f"for {s} in itertools.combinations({v_}, {r}))")
    return Prog((f"{e} = {E.py}", f"{v_} = {{{x} for {u}, {v}, {w} in {e} for {x} in ({u}, {v})}}"),
                f"min(sum({w} for {u}, {v}, {w} in {t}) for {t} in itertools.combinations({e}, len({v_}) - 1) if {tree})")


def _mst_weight_map(E) -> Prog:
    """A map from each edge (u, v) to its weight, built from the triples the question lists."""
    _spanning(E)
    e = _name(E, "E")
    v_, t, u, v, w, x, uv, s, r = fresh({e}, "V", "T", "u", "v", "w", "x", "uv", "S", "r")
    tree = (f"all(any(({u} in {s}) != ({v} in {s}) for {u}, {v} in {t}) for {r} in range(1, len({v_})) "
            f"for {s} in itertools.combinations({v_}, {r}))")
    return Prog((f"{e} = {{({u}, {v}): {w} for {u}, {v}, {w} in {E.ordered()}}}",
                 f"{v_} = {{{x} for {uv} in {e} for {x} in {uv}}}"),
                f"min(sum({e}[{uv}] for {uv} in {t}) for {t} in itertools.combinations({e}, len({v_}) - 1) if {tree})")


def _mst_reference(E) -> str:
    """Kruskal's algorithm with a union-find (a route no emitter takes)."""
    edges = sorted(_value(E.atom.node), key=lambda e: e[2])
    parent = {x: x for e in edges for x in e[:2]}

    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    total = 0
    for u, v, w in edges:
        ru, rv = root(u), root(v)
        if ru != rv:
            parent[ru] = rv
            total += w
    return str(total)


def _mst_parity(rng: random.Random) -> Case:
    """74.15's range (seeds 1-400): 4 to 7 vertices 0..n-1, n edges (a spanning tree and one more edge), weights 1 to
    29, listed in a random order; written in the bracket form HARD-4-DESIGN proposes for the sibling."""
    n = rng.randint(4, 7)
    order = list(range(n))
    rng.shuffle(order)
    edges = {tuple(sorted((order[i], order[rng.randrange(i)]))) for i in range(1, n)}
    while len(edges) < n:
        u, v = rng.sample(range(n), 2)
        edges.add((min(u, v), max(u, v)))
    listed = [(u, v, rng.randint(1, 29)) for u, v in edges]
    rng.shuffle(listed)
    data = ",".join(f"({u},{v},{w})" for u, v, w in listed)
    return Case(f"A weighted graph has edges E=[{data}] (an edge is (u,v,weight)). Find the total weight of a minimum "
                "spanning tree.", "mst_weight(d1)")


@register
def mst_weight() -> Op:
    return Op(
        name="mst_weight",
        params=(("E", T("Structure[Set[Tuple[Int, Int, Int]]]")),),
        result_type=INT,
        python_emitters=(Emitter("min over spanning trees of the edge triples", _mst_triples),
                         Emitter("min over spanning trees of a weight map", _mst_weight_map)),
        comparator="int",
        why="the `total weight` of a `minimum spanning tree`: the least weight over every set of |V| - 1 edges that "
            "crosses each cut (the definition, not Kruskal's steps), over the edge triples or a weight map",
        words=("total weight", "minimum spanning tree"),
        parity=_mst_parity,
        reference=_mst_reference,
        module="discrete",
    )
