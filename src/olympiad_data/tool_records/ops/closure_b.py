"""Python ops of the rounded-closure stages 46.1-49.6 (Spec 03, W-RC46): the lanes Lean cannot type.

46.5 asks for the orbit of a start point under a finite map, iterated until a value repeats, and its length. The
orbit's length changes with the question (1 to 6 points in seeds 1-400), and a Lean lane has one hole type, which
`lane_spec` writes for scalars, sets, tuples, vectors of a fixed length and matrices only (`_parse_type('List ℕ')`
raises `hole_type_unsupported`), so the lane is Python (STYLE §6.1: Lean fails the probe). The Lean lanes of these
bands are in `ops/lean_closure_b.py`.

| op | asks for | emitters |
|---|---|---|
| `orbit_until_repeat(f, start)` | the points start, f(start), f(f(start)), ... before the first repeat, and their count (46.5) | a search loop that steps a point; a search loop that extends the orbit from its last point; a search loop that appends the next point while it grows the `set` of the orbit |

The parity generator draws inside the generator's ranges (`rounded_closure_bandc._b_46_5`: n in 4..7, a random map,
a random start) in the generator's eight frames (`rounded_closure_bandc.spin`). The reference walks the sequence of
iterates f^k(start), k = 0..n, and cuts it at the first index whose value occurs earlier (`list.index`), a route
neither emitter takes (N-53).
"""
from __future__ import annotations

import random

from olympiad_data.tool_records.ops.registry import Case, Emitter, NotApplicable, Op, Prog, T, register, fresh


def _op(name: str, params: tuple, result_type, emitters: tuple, comparator: str, why: str, words: tuple, parity,
        reference) -> Op:
    return Op(name=name, params=params, result_type=result_type, python_emitters=emitters, comparator=comparator,
              why=why, words=words, parity=parity, reference=reference, module="closure_b")


# ---------------------------------------------------------------- argument helpers

def _int(a) -> int:
    v = a.atom.value
    if not v.is_Integer:
        raise NotApplicable(f"{a.atom.text!r} is not an integer")
    return int(v)


def _table(a) -> list:
    """A finite map on {0..n-1} written as its value list (`[4,0,2,0,3]`): every value is an input."""
    node = a.atom.node
    if node[0] != "group" or node[2] or not node[3] or any(x[:2] != ("atom", "number") for x in node[3]):
        raise NotApplicable(f"{a.atom.text!r} is not a flat list of numbers")
    texts = [x[2] for x in node[3]]
    if any(not t.isdigit() for t in texts):
        raise NotApplicable(f"{a.atom.text!r} holds a number that is not a natural number")
    vals = [int(t) for t in texts]
    if any(v >= len(vals) for v in vals):
        raise NotApplicable(f"{a.atom.text!r} leaves its domain 0..{len(vals) - 1}")
    return vals


def _checked(f, start) -> tuple:
    """(name of the map, its line, the start): the question's map bound under its name, the start a point of its
    domain."""
    vals = _table(f)
    s = _int(start)
    if not 0 <= s < len(vals):
        raise NotApplicable(f"the start {s} is not in 0..{len(vals) - 1}")
    name = f.name or "f"
    return name, f"{name} = {f.ordered()}", s


# ---------------------------------------------------------------- 46.5: the orbit of a start point

def _orbit_step(f, start) -> Prog:
    """`orbit = [start]`, then step x = f(x) and append it while it is new."""
    name, line, s = _checked(f, start)
    orbit, x = fresh({name}, "orbit", "x")
    step = f"while {x} not in {orbit}:\n    {orbit} += [{x}]\n    {x} = {name}[{x}]"
    return Prog((line, f"{orbit} = [{start.py}]", f"{x} = {name}[{start.py}]", step), f"({orbit}, len({orbit}))")


def _orbit_extend(f, start) -> Prog:
    """`orbit = [start]`, then append the image of the last point while it is new."""
    name, line, s = _checked(f, start)
    (orbit,) = fresh({name}, "orbit")
    step = f"while {name}[{orbit}[-1]] not in {orbit}:\n    {orbit} += [{name}[{orbit}[-1]]]"
    return Prog((line, f"{orbit} = [{start.py}]", step), f"({orbit}, len({orbit}))")


def _orbit_grow(f, start) -> Prog:
    """`orbit = [start]`, then append the image of the last point while it makes the set of the orbit larger (the
    orbit's points are distinct, so the set grows exactly when the image is new)."""
    name, line, s = _checked(f, start)
    (orbit,) = fresh({name}, "orbit")
    step = f"while len(set({orbit} + [{name}[{orbit}[-1]]])) > len({orbit}):\n    {orbit} += [{name}[{orbit}[-1]]]"
    return Prog((line, f"{orbit} = [{start.py}]", step), f"({orbit}, len({orbit}))")


def _orbit_reference(f, start) -> str:
    """The iterates f^k(start), k = 0..n, cut at the first index whose value occurred before (the first repeat)."""
    vals, s = _table(f), _int(start)
    seq = [s]
    for _ in range(len(vals)):
        seq.append(vals[seq[-1]])
    cut = next(k for k in range(1, len(seq)) if seq.index(seq[k]) < k)
    orbit = seq[:cut]
    return f"({orbit}, {len(orbit)})"


_FRAMES_46_5 = ("{core} Data: {data}.", "{title}. {core} Given {data}.",
                "Work the exact case. {core} Setup: {data}.", "{core} Here {data}.",
                "Task ({subject}): {core} Inputs: {data}.", "{core} Use the stated data: {data}.",
                "Compute exactly. {core} Values: {data}.", "{Subject} — {core} With {data}.")


def _orbit_parity(rng: random.Random) -> Case:
    """46.5's range (`_b_46_5`): n in 4..7, each value drawn from 0..n-1, a random start; the generator's frames."""
    n = rng.randint(4, 7)
    f = [rng.randrange(n) for _ in range(n)]
    start = rng.randrange(n)
    title = "Idempotent and Iteration Orbits"
    subject = title[:1].lower() + title[1:]
    data = f"f=[{','.join(map(str, f))}] on \\{{0..{n - 1}\\}}, start={start}"
    q = rng.choice(_FRAMES_46_5).format(core="Iterate f from the start and give its orbit.", title=title,
                                        subject=subject, Subject=subject.capitalize(), data=data)
    return Case(q, f"orbit_until_repeat(d1, n{n + 2})", wording="0")


@register
def orbit_until_repeat() -> Op:
    return _op("orbit_until_repeat", (("f", T("Structure")), ("start", T("Int"))), T("Tuple[List[Int], Int]"),
               (Emitter("while x not in orbit: orbit += [x]; x = f[x]", _orbit_step, loop=True),
                Emitter("while f[orbit[-1]] not in orbit: orbit += [f[orbit[-1]]]", _orbit_extend, loop=True),
                Emitter("while len(set(orbit + [f[orbit[-1]]])) > len(orbit): orbit += [f[orbit[-1]]]", _orbit_grow,
                        loop=True)),
               "record",
               "`iterate f from the start` and `give its orbit`: the points start, f(start), f(f(start)), ... up to "
               "the first one that repeats, and their count, by a search loop over the question's table (46.5); "
               "prints the orbit list and its length",
               ("iterate f from the start", "give its orbit"),
               _orbit_parity, _orbit_reference)
