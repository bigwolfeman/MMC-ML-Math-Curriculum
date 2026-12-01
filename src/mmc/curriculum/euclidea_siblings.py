"""Curriculum descriptors of the SIB-GEO Euclidea sibling stages (bands 9-11).

Pure data. ``stages.py`` adds one geometry ``SubStageConfig`` per row. These
are new stages (``beside_of`` is None for every row: no old lane is replaced,
Maintainer ruling R1), from GEOMETRY-VARIANTS-1
(``docs/specs/02-track-b-curriculum-and-rl/traces/GEOMETRY-VARIANTS-1.md``).
The generators are in ``generators/geometry/euclidea_{triangles,circles,
coordinates}.py``; ``min_steps``/``max_steps`` are the measured trace line
counts of each stage's lanes.
"""
from __future__ import annotations

from typing import NamedTuple, Optional


class EuclideaStage(NamedTuple):
    stage: str
    beside_of: Optional[str]
    name: str
    description: str
    min_steps: int
    max_steps: int


SIBLING_STAGES: tuple[EuclideaStage, ...] = (
    EuclideaStage("9.17", None, "Law of Cosines at 60 Degrees",
                  "BC from AB, AC and ∠BAC=60°: BC²=AB²+AC²−AB·AC", 9, 9),
    EuclideaStage("10.14", None, "Tangent Length from an External Point",
                  "PT from the radius and OP: PT²=OP²−r²", 10, 10),
    EuclideaStage("10.15", None, "Chord from Its Distance to the Centre",
                  "AB from r and OM: AB=2√(r²−OM²)", 12, 12),
    EuclideaStage("10.16", None, "Thales Third Side",
                  "CB from the diameter AB and CA: CB²=AB²−CA²", 10, 10),
    EuclideaStage("10.17", None, "Incircle Tangent Length",
                  "AF from the three sides: AF=(CA+AB−BC)/2", 12, 12),
    EuclideaStage("10.18", None, "Right Angle at C Verdict",
                  "Decide whether ∠ACB is right for lattice A, B, C: CA·CB=0", 12, 12),
    EuclideaStage("10.19", None, "Intersecting Chords",
                  "PD from PA, PB, PC: PA·PB=PC·PD", 8, 8),
    EuclideaStage("11.20", None, "Circumcentre and Circumradius of Lattice Points",
                  "Centre by Cramer on two bisector equations, or the radius √m", 17, 21),
    EuclideaStage("11.21", None, "Perpendicular Bisector",
                  "Axis point P=(x, 0) with PA=PB, or the membership verdict of a point", 9, 11),
    EuclideaStage("11.22", None, "Reflection in a Line",
                  "Image of P in the line AB: foot H, then P′=2H−P", 13, 13),
    EuclideaStage("11.23", None, "Parallelogram Law",
                  "Other diagonal from two sides and a diagonal, or a rhombus side from the diagonals", 10, 11),
    EuclideaStage("11.24", None, "Heron Shortest Path",
                  "Least PX+XQ over the x-axis by reflecting Q: PQ′", 12, 12),
)
