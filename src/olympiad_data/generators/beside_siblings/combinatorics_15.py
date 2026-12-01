"""Band 15 beside siblings.

15.19 ``domino_region_tiling`` (beside 15.5 ``domino_coloring_obstruction``).

Requirement: band-15 family file §8 B-1 and B-3
(``docs/specs/02-track-b-curriculum-and-rl/traces/band-15-combinatorics/strategy.md``).
The old question gives two colour counts and no region, and answers
``possible`` whenever the counts are equal. Equal counts are necessary, not
sufficient (NONE-LANES-1 §3: the region {(0,0), (0,3)} has one square of each
colour and no tiling), so
the old answer is wrong in general and no statement pins it.

The sibling states the region: the lattice squares (x, y) with 0 ≤ x ≤ a,
0 ≤ y ≤ b, minus two named squares. It labels a draw by one of two rules only:

- ``not possible`` when the two colour classes (x + y even, x + y odd) differ in
  size: every domino covers one square of each class;
- ``possible`` when the classes are equal AND the canonical scan (family file
  §9 F-10) tiles the region: scan the squares in lexicographic order (x, then
  y), cover the first uncovered square by the upward domino when its upper
  square is in the region and uncovered, else by the rightward one.

A draw with equal classes where the scan fails is rejected and redrawn (no
proof text exists for it). The two verdicts are drawn 50/50 (B-3).

The DSL trace counts the two classes (rectangle, then the removed squares),
and on the ``possible`` branch writes the scan's tiling one column per line.
"""

from __future__ import annotations

import random

from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import Draw, SiblingGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

Cell = tuple[int, int]
# (anchor cell, direction): "up" covers (x, y) and (x, y + 1); "right" covers (x, y) and (x + 1, y).
Domino = tuple[Cell, str]

# Board side ranges: x in [0, a], y in [0, b], with 8 to 20 squares. A board of
# fewer than 8 squares leaves at most 4 after the removal: too small for the
# colour count or the scan to carry any work (band-15 §8 B-10). The 20-square
# cap (W-15, maintainer 2026-10-05 "make it smaller"; it was 30): the Lean record of
# a `possible` draw lists the scan's dominoes, so its length grows with the
# board. Measured over seeds 1-400 (W-15): at 20 squares the longest record is
# 396 SmolLM2 tokens in the Lean form (`possible`; `not possible` is 481-484 at every
# size, set by the question) and 436 StarCoder2 / 428 SmolLM2 tokens in the DSL
# form (30 squares: 436 Lean, 486 / 477 DSL); the space keeps 1,388 labelled
# instances and 340 distinct instances in 400 draws (30 squares: 3,027 and 356).
SIDE_MIN, SIDE_MAX = 1, 5
MIN_SQUARES, MAX_SQUARES = 8, 20

_QUESTIONS = (
    "A board has the squares (x, y) with 0 ≤ x ≤ {a} and 0 ≤ y ≤ {b}. The squares {r1} and {r2} are removed. "
    "Is a domino tiling of the remaining squares possible?",
    "Remove the squares {r1} and {r2} from the board of squares (x, y) with 0 ≤ x ≤ {a}, 0 ≤ y ≤ {b}. "
    "Is it possible to tile the rest with dominoes?",
    "The region is the grid of squares (x, y), 0 ≤ x ≤ {a}, 0 ≤ y ≤ {b}, without the squares {r1} and {r2}. "
    "Is a tiling of the region by dominoes possible?",
    "Take the squares (x, y) with 0 ≤ x ≤ {a} and 0 ≤ y ≤ {b}, and delete {r1} and {r2}. "
    "Decide whether dominoes can tile what is left: possible or not possible?",
)


def region(a: int, b: int, removed: tuple[Cell, Cell]) -> set[Cell]:
    cells = {(x, y) for x in range(a + 1) for y in range(b + 1)}
    return cells - set(removed)


def colour_counts(cells: set[Cell]) -> tuple[int, int]:
    even = sum(1 for x, y in cells if (x + y) % 2 == 0)
    return even, len(cells) - even


def canonical_tiling(cells: set[Cell]) -> list[Domino] | None:
    """The family file's §9 F-10 scan; None when it gets stuck."""
    covered: set[Cell] = set()
    out: list[Domino] = []
    for cell in sorted(cells):
        if cell in covered:
            continue
        up = (cell[0], cell[1] + 1)
        right = (cell[0] + 1, cell[1])
        if up in cells and up not in covered:
            out.append((cell, "up"))
            covered |= {cell, up}
        elif right in cells and right not in covered:
            out.append((cell, "right"))
            covered |= {cell, right}
        else:
            return None
    return out


def verdict(a: int, b: int, removed: tuple[Cell, Cell]) -> tuple[str, list[Domino] | None]:
    """(label, tiling) by the two admitted rules; label 'reject' otherwise."""
    cells = region(a, b, removed)
    even, odd = colour_counts(cells)
    if even != odd:
        return "not possible", None
    tiling = canonical_tiling(cells)
    if tiling is None:
        return "reject", None
    return "possible", tiling


def _cell(c: Cell) -> str:
    return f"({c[0]}, {c[1]})"


def _trace_cell(c: Cell) -> str:
    return f"({c[0]},{c[1]})"


@GeneratorRegistry.register("domino_region_tiling_15_19")
class DominoRegionTilingGenerator(SiblingGenerator):
    STAGE = "15.19"
    BESIDE_OF = "15.5"
    DOMAIN = Domain.COMBINATORICS
    FAMILY = "domino_region_tiling"
    LANES = (("domino_region_tiling", "_domino_region_tiling"),)

    def _domino_region_tiling(self, rng: random.Random) -> Draw:
        want = "possible" if rng.random() < 0.5 else "not possible"
        while True:
            a = rng.randint(SIDE_MIN, SIDE_MAX)
            b = rng.randint(SIDE_MIN, SIDE_MAX)
            if not MIN_SQUARES <= (a + 1) * (b + 1) <= MAX_SQUARES:
                continue
            cells = sorted((x, y) for x in range(a + 1) for y in range(b + 1))
            r1, r2 = sorted(rng.sample(cells, 2))
            label, tiling = verdict(a, b, (r1, r2))
            if label == want:
                break
        question = rng.choice(_QUESTIONS).format(a=a, b=b, r1=_cell(r1), r2=_cell(r2))
        steps = self._trace(question, a, b, (r1, r2), label, tiling)
        branch = f"{label}:cols={a + 1}"
        instance = [a, b, list(r1), list(r2)]
        data = {
            "a": a,
            "b": b,
            "removed": [list(r1), list(r2)],
            "tiling": [[list(c), d] for c, d in tiling] if tiling else None,
        }
        return Draw(question=question, steps=steps, answer=label, instance=instance, branch=branch, data=data)

    @staticmethod
    def _trace(question: str, a: int, b: int, removed: tuple[Cell, Cell], label: str, tiling):
        r1, r2 = removed
        n0 = (a + 1) * (b + 1)
        e0 = (n0 + 1) // 2
        o0 = n0 - e0
        c1, c2 = sum(r1) % 2, sum(r2) % 2
        k_even = (c1 == 0) + (c2 == 0)
        k_odd = 2 - k_even
        even, odd = e0 - k_even, o0 - k_odd
        t = (
            Trace(question, max_lines=8 + (a + 1) + 3, strict_grounding=False)
            .given(f"R=[0,{a}]×[0,{b}]∖{{{_trace_cell(r1)},{_trace_cell(r2)}}}")
            .goal("domino tiling of R?")
            .route("coloring_invariant")
            .inv("c(x,y)=(x+y) \\bmod 2; |D∩{c=0}|=|D∩{c=1}|=1 ∀ domino D")
            .eval(f"N=({a}+1)·({b}+1)={n0}")
            .eval(f"c=0: ⌈{n0}/2⌉={e0}; c=1: {n0}−{e0}={o0}")
            .eval(f"c{_trace_cell(r1)}=({r1[0]}+{r1[1]}) \\bmod 2={c1}; c{_trace_cell(r2)}=({r2[0]}+{r2[1]}) \\bmod 2={c2}")
            .eval(f"c=0: {e0}−{k_even}={even}; c=1: {o0}−{k_odd}={odd}")
        )
        if label == "not possible":
            return t.check(f"{even}≠{odd} → not possible ✓").answer(label).build()
        t = t.gate(f"{even}={odd} → canonical scan")
        by_col: dict[int, list[str]] = {x: [] for x in range(a + 1)}
        for (x, y), d in tiling:
            by_col[x].append(f"{_trace_cell((x, y))}{'↑' if d == 'up' else '→'}")
        for x in range(a + 1):
            t = t.wit(f"x={x}: " + (", ".join(by_col[x]) if by_col[x] else "∅"))
        count = len(tiling)
        return t.check(f"{count}·2={2 * count}={n0}−2 ✓").answer(label).build()
