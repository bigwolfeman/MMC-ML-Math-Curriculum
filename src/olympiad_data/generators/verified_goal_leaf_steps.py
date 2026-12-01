"""Derivation renderers for the verified-goal generators (stages 58-62).

Why this module exists
----------------------
``verified_goal.py`` builders compute a structured ``leaves`` record -- one
entry per independently-recomputable sub-result, each carrying its ``op``, its
``args`` (the RAW givens) and its ``value``. Until 2026-07-25 that record was
routed only to ``cert_payload`` for the certification oracle and never into
``Problem.steps``: ``generate_reasoning()`` literally returned ``()``.

The consequence was 55 stages whose trace body was byte-identical across every
sample. Stage 58.1 showed the model ``A=(-3,0), B=(1,1), C=(5,3)``, then seven
constant ceremony lines, then ``answer: 4`` -- the determinant that *is* the
skill was never computed anywhere in the trace. Those stages were **certified
correct and unlearnable at the same time**: certification proves the answer is
right, not that the trace derives it.

This module turns each leaf back into visible derivation lines, so the trace
shows the work the builder already did.

Contract for a renderer
-----------------------
``@renders("op_name", goal="...")`` registers a callable taking the leaf ``dict``
(``{"id", "op", "args", "value"}``) and returning a tuple of trace lines
(without the ``<|k|>`` step prefix -- the formatter adds those). Per
``generators/CLAUDE.md``:

* **Read the builder, never guess the formula.** Every op here has a ``_g_*``
  implementation in ``verified_goal.py``; the renderer must reproduce *that*
  arithmetic. A renderer that invents a plausible-looking formula produces a
  trace that contradicts its own answer, which is worse than no trace at all.
* **Pure notation.** UTF-8 math symbols or LaTeX, no English words. Use
  ``MINUS``, never an ASCII hyphen.
* **One transformation per line.** If a human would need mental math to check a
  line, split it. Two *independent parallel* subexpressions may share a line
  (``eval: a=…; b=…``) because that is a products-then-combine idiom, not a
  fused chain.
* **Exact arithmetic**, and **derive, don't restate**: a line that merely
  repeats a value already in ``given:`` adds no signal.

Coverage
--------
An op with no registered renderer contributes no derivation lines -- it
degrades to the old (broken) behaviour rather than crashing generation. That
gap is not silent: ``tests/generators/test_verified_goal_leaf_steps.py``
enumerates every op emitted across all stages and fails while any is
unrendered, and separately fails if a fully-rendered stage's trace body is
constant across seeds.
"""
from __future__ import annotations

import re
from typing import Callable, Iterable, Sequence

from olympiad_data.generators.trace_notation import MINUS, num, paren, signed

__all__ = [
    "renders",
    "render_leaves",
    "render_leaf_groups",
    "render_leaf_goal",
    "render_leaf_route",
    "unrendered_leaf_ops",
    "leaf_coverage_report",
    "MINUS",
    "num",
    "signed",
    "paren",
]

_LEAF_RENDERERS: dict[str, Callable[[dict], Iterable[str]]] = {}
_LEAF_GOALS: dict[str, str] = {}

#: Separators for multi-leaf records (assembly stages): the goals are joined as
#: a conjunction, the route as the ordered list of techniques.
GOAL_JOIN = " ∧ "
ROUTE_JOIN = ", "


def renders(*ops: str, goal: str) -> Callable[[Callable[[dict], Iterable[str]]], Callable[[dict], Iterable[str]]]:
    """Register a renderer for one or more leaf op names.

    ``goal`` is the mathematical objective the op is solved FOR, and it is the
    ``goal:`` line's payload. Mandatory, for the same reason it is mandatory in
    ``verified_goal_steps.renders``: until 2026-09-04 every stage in 58-62
    printed ``goal: certify verified_geometry_58_1`` -- the generator's own
    name, which is the stage index in disguise -- because no op knew what it
    was for. Same rules as the breadth registry: instance-independent (no
    digits), no stage/family identifier, no ``GOAL_JOIN`` inside it.
    """
    # Same identifier rule as tests/generators/test_verified_goal_goals.py: a
    # formula constant (`4xy`) is fine, a stage index (`58_1`, `58.1`) is not.
    if not goal or GOAL_JOIN in goal or re.search(r"verified|certify|\d+[._]\d+", goal):
        raise ValueError(f"leaf goal {goal!r} for {ops} is not a mathematical objective")

    def deco(fn: Callable[[dict], Iterable[str]]) -> Callable[[dict], Iterable[str]]:
        for op in ops:
            if op in _LEAF_RENDERERS:
                raise ValueError(f"duplicate leaf renderer for op {op!r}")
            _LEAF_RENDERERS[op] = fn
            _LEAF_GOALS[op] = goal
        return fn

    return deco


def render_leaf_goal(leaves: Sequence[dict] | None) -> str:
    """The objective of a record: every leaf's goal, in order, duplicates collapsed."""
    if not leaves:
        raise ValueError("cannot state a goal for a record with no leaves")
    parts: list[str] = []
    for leaf in leaves:
        op = str(leaf.get("op", ""))
        try:
            goal = _LEAF_GOALS[op]
        except KeyError:
            raise ValueError(
                f"no goal registered for leaf op {op!r} -- register it with "
                f"@renders(..., goal=...) beside that op's renderer"
            ) from None
        if goal not in parts:
            parts.append(goal)
    return GOAL_JOIN.join(parts)


def render_leaf_route(leaves: Sequence[dict] | None) -> str:
    """The techniques a record applies, in order: its leaf op names (the ``route:`` line)."""
    if not leaves:
        raise ValueError("cannot state a route for a record with no leaves")
    ops: list[str] = []
    for leaf in leaves:
        op = str(leaf.get("op", ""))
        if op and op not in ops:
            ops.append(op)
    return ROUTE_JOIN.join(ops)


def _resolve_refs(args: dict, values: dict[str, object]) -> tuple[dict, tuple[str, ...]]:
    """Substitute ``{"$ref": "L1"}`` args with the referenced leaf's value.

    On assembly stages a later leaf consumes an earlier one, so its args carry a
    reference rather than a literal. Resolving here keeps every renderer free of
    ref-handling: a renderer always sees plain values. The substitutions are
    returned so the caller can emit an explicit handoff line, which is what
    makes the dependency chain visible in the trace instead of implied.
    """
    resolved: dict = {}
    handoffs: list[str] = []
    for key, value in args.items():
        if isinstance(value, dict) and "$ref" in value:
            lid = str(value["$ref"])
            resolved[key] = values.get(lid)
            handoffs.append(f"use: {key}={lid}={num(values.get(lid))}")
        else:
            resolved[key] = value
    return resolved, tuple(handoffs)


def render_leaf_groups(leaves: Sequence[dict] | None) -> tuple[tuple[str, ...], ...]:
    """Derivation lines for each leaf, in order, with ``$ref`` args resolved.

    Returns one tuple of lines per input leaf (empty when the op has no
    registered renderer), so the caller can interleave each leaf's work with its
    own ``prove_leaf:`` marker.
    """
    if not leaves:
        return ()
    values: dict[str, object] = {}
    groups: list[tuple[str, ...]] = []
    for leaf in leaves:
        fn = _LEAF_RENDERERS.get(str(leaf.get("op", "")))
        if fn is None:
            groups.append(())
        else:
            resolved, handoffs = _resolve_refs(dict(leaf.get("args") or {}), values)
            groups.append(handoffs + tuple(fn({**leaf, "args": resolved})))
        values[str(leaf.get("id"))] = leaf.get("value")
    return tuple(groups)


def render_leaves(leaves: Sequence[dict] | None) -> tuple[str, ...]:
    """Flat derivation lines for every leaf that has a registered renderer."""
    return tuple(line for group in render_leaf_groups(leaves) for line in group)


def unrendered_leaf_ops(leaves: Sequence[dict] | None) -> tuple[str, ...]:
    """Ops present in ``leaves`` with no registered renderer."""
    if not leaves:
        return ()
    return tuple(
        sorted({str(l.get("op", "")) for l in leaves if str(l.get("op", "")) not in _LEAF_RENDERERS})
    )


def leaf_coverage_report(all_ops: Iterable[str]) -> str:
    """Human-readable coverage summary over an observed leaf-op vocabulary."""
    observed = sorted(set(all_ops))
    missing = [op for op in observed if op not in _LEAF_RENDERERS]
    covered = len(observed) - len(missing)
    lines = [f"verified-goal leaf coverage: {covered}/{len(observed)} ops rendered"]
    if missing:
        lines.append("missing renderers:")
        lines.extend(f"  - {op}" for op in missing)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Exemplar renderers (band 58 geometry). The remaining ops live in the cluster
# modules imported at the end of this file.
# ---------------------------------------------------------------------------


@renders("det", goal="det(A,B,C)")
def _det(leaf: dict) -> tuple[str, ...]:
    """Orientation determinant of (A,B,C).

    Mirrors ``verified_goal._g_det``:
        (b0−a0)(c1−a1) − (b1−a1)(c0−a0)
    """
    a, b, c = leaf["args"]["a"], leaf["args"]["b"], leaf["args"]["c"]
    dbx, dby = b[0] - a[0], b[1] - a[1]
    dcx, dcy = c[0] - a[0], c[1] - a[1]
    left, right = dbx * dcy, dby * dcx
    return (
        f"rw: det=(Bx{MINUS}Ax)(Cy{MINUS}Ay){MINUS}(By{MINUS}Ay)(Cx{MINUS}Ax)",
        f"eval: Bx{MINUS}Ax={num(b[0])}{MINUS}{paren(a[0])}={num(dbx)}; "
        f"Cy{MINUS}Ay={num(c[1])}{MINUS}{paren(a[1])}={num(dcy)}",
        f"eval: By{MINUS}Ay={num(b[1])}{MINUS}{paren(a[1])}={num(dby)}; "
        f"Cx{MINUS}Ax={num(c[0])}{MINUS}{paren(a[0])}={num(dcx)}",
        f"eval: {num(dbx)}·{paren(dcy)}={num(left)}; {num(dby)}·{paren(dcx)}={num(right)}",
        f"eval: det={num(left)}{MINUS}{paren(right)}={num(leaf['value'])}",
    )


@renders("midpoint", goal="mid(AB)")
def _midpoint(leaf: dict) -> tuple[str, ...]:
    """Midpoint of AB. Mirrors ``_g_midpoint`` (floor division on integers)."""
    a, b = leaf["args"]["a"], leaf["args"]["b"]
    sx, sy = a[0] + b[0], a[1] + b[1]
    value = leaf["value"]
    return (
        f"rw: M=((Ax+Bx)/2,(Ay+By)/2)",
        f"eval: Ax+Bx={num(a[0])}{signed(b[0])}={num(sx)}; Ay+By={num(a[1])}{signed(b[1])}={num(sy)}",
        f"eval: M=({num(sx)}/2,{num(sy)}/2)=({num(value[0])},{num(value[1])})",
    )


@renders("mod", goal="x mod m")
def _mod(leaf: dict) -> tuple[str, ...]:
    """v mod m. Mirrors ``_g_mod``.

    Shown as the division identity v = m·q + r with 0 <= r < m, so the residue
    is derived rather than asserted.
    """
    v, m = leaf["args"]["v"], leaf["args"]["m"]
    r = leaf["value"]
    q = (v - r) // m
    return (
        f"rw: {num(v)}={num(m)}·q+r, 0≤r<{num(m)}",
        f"eval: q={num(q)}; {num(m)}·{num(q)}={num(m * q)}",
        f"eval: r={num(v)}{MINUS}{paren(m * q)}={num(r)}",
    )


# ---------------------------------------------------------------------------
# Cluster renderer modules. Imported last so `renders`, `num`, `signed` and
# `paren` are defined before the cluster modules register against them. Cluster
# modules must not import anything else from this module, to keep the
# dependency one-directional.
# ---------------------------------------------------------------------------

from olympiad_data.generators import (  # noqa: E402,F401  (import-for-side-effect)
    verified_goal_leaf_steps_geo,
    verified_goal_leaf_steps_ineq,
    verified_goal_leaf_steps_fe,
    verified_goal_leaf_steps_comb,
    verified_goal_leaf_steps_mixed,
)
