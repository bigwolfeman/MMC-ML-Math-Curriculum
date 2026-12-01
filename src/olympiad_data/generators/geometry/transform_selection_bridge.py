"""Stage 64.12 transformation-family selection bridge.

Every branch here used to be a lookup: one fixed question per invariant and a
fixed family name for an answer, so the whole stage was 18 questions and 5
answers no matter how many samples were drawn. The mathematics of the stage --
which transformation family fixes which invariant -- is decidable from the map
itself, so each branch now DRAWS a map and decides:

  * conformality is read off AᵀA (=I euclidean, =k²I similarity, else affine),
  * parallelism is read off the bottom row of the homogeneous matrix,
  * the projective invariant (cross-ratio), the similarity ratio, the affine
    area scale |det A| and a Mobius image are computed as values.

That mixes verdict answers with value answers on purpose: the classification
lanes carry the pedagogy, the value lanes stop a single verdict string from
being the modal answer of the stage.
"""

from __future__ import annotations

import random
from fractions import Fraction
from math import isqrt
from typing import List, Optional, Sequence

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS, num, paren, signed

__all__ = ["TransformSelectionBridgeGenerator"]

# The eight integer orthogonal 2x2 matrices (signed permutations). These are
# exactly the linear maps with AᵀA=I over Z, i.e. the euclidean lane.
_ORTHOGONAL = (
    (1, 0, 0, 1), (1, 0, 0, -1), (-1, 0, 0, 1), (-1, 0, 0, -1),
    (0, 1, 1, 0), (0, 1, -1, 0), (0, -1, 1, 0), (0, -1, -1, 0),
)
# a²+b²=c²: [[a,−b],[b,a]] is a rotation scaled by c, so AᵀA=c²I exactly and
# the similarity ratio is the integer c -- no square roots enter the trace.
_TRIPLES = ((3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25), (20, 21, 29))


def _step(content: str, operation: str = "calc") -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _choice(rng: random.Random, values: Sequence):
    return values[rng.randrange(len(values))]


def _fmt(value) -> str:
    return num(Fraction(value)) if isinstance(value, (Fraction, int)) else str(value)


def _par(value) -> str:
    return paren(Fraction(value))


def _z_linear(coeff: int, constant: int) -> str:
    """`3z+2`, `−z`, `z−5`, `4` -- never `1z` and never a doubled sign."""
    if coeff == 0:
        return _fmt(constant)
    head = "z" if coeff == 1 else (f"{MINUS}z" if coeff == -1 else f"{_fmt(coeff)}z")
    if constant == 0:
        return head
    return f"{head}{'+' if constant > 0 else MINUS}{abs(constant)}"


def _matrix(a: int, b: int, c: int, d: int) -> str:
    return f"[[{_fmt(a)},{_fmt(b)}],[{_fmt(c)},{_fmt(d)}]]"


def _problem(*, question: str, steps: tuple[ReasoningStep, ...], answer: str, problem_type: str) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage="64.12",
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=None,
        symbolic_answer=answer,
    )


@GeneratorRegistry.register("transform_selection_bridge_64_12")
class TransformSelectionBridgeGenerator(ProblemGenerator):
    @property
    def stage(self) -> str:
        return "64.12"

    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    @property
    def problem_types(self) -> List[str]:
        return [
            "cross_ratio_pgl",
            "parallel_affine",
            "distance_euclidean",
            "angle_similarity",
            "general_circle_mobius",
            "area_scale_affine",
        ]

    def generate_reasoning(self, problem_data):
        return ()

    def _draw_general_matrix(self, rng: random.Random) -> tuple[int, int, int, int]:
        """An invertible integer matrix that is NOT conformal (AᵀA not scalar)."""
        while True:
            a, b, c, d = (rng.randint(-6, 6) for _ in range(4))
            if a * d - b * c == 0:
                continue
            # conformal <=> a²+c² == b²+d² and ab+cd == 0
            if a * a + c * c == b * b + d * d and a * b + c * d == 0:
                continue
            return a, b, c, d

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "cross_ratio_pgl":
            # The cross-ratio is THE projective invariant; computing it is the
            # only way to certify that a map is in PGL rather than recalling a
            # containment. Four distinct integers give an exact rational.
            while True:
                points = [rng.randint(-8, 8) for _ in range(4)]
                if len(set(points)) == 4:
                    break
            x1, x2, x3, x4 = points
            d13, d24 = x1 - x3, x2 - x4
            d23, d14 = x2 - x3, x1 - x4
            value = Fraction(d13 * d24, d23 * d14)
            answer = _fmt(value)
            listing = ",".join(_fmt(p) for p in points)
            question = _choice(
                rng,
                (
                    f"Compute the $PGL$ invariant $CR$ for $(x1,x2,x3,x4)=({listing})$.",
                    f"Find $CR(x1,x2,x3,x4)$ for $({listing})$.",
                    f"$(x1,x2,x3,x4)=({listing})$. Compute the cross-ratio.",
                ),
            )
            steps = (
                _step(f"x1−x3={_fmt(x1)}−{_par(x3)}={_fmt(d13)},x2−x4={_fmt(x2)}−{_par(x4)}={_fmt(d24)}", "diff"),
                _step(f"x2−x3={_fmt(x2)}−{_par(x3)}={_fmt(d23)},x1−x4={_fmt(x1)}−{_par(x4)}={_fmt(d14)}", "diff"),
                _step("CR=((x1−x3)(x2−x4))/((x2−x3)(x1−x4))", "formula"),
                _step(
                    f"CR=({_par(d13)}·{_par(d24)})/({_par(d23)}·{_par(d14)})"
                    f"={_fmt(d13 * d24)}/{_par(d23 * d14)}",
                    "substitute",
                ),
                # The reduction is shown on the line that performs it: a bare
                # `CR=1/12` after `CR=−6/(−72)` would introduce 12 with nothing
                # on the line to derive it from.
                _step(f"CR={_fmt(d13 * d24)}/{_par(d23 * d14)}={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, problem_type=problem_type)

        if problem_type == "parallel_affine":
            # A homogeneous map preserves parallelism exactly when its bottom
            # row is (0,0,1): then no finite point is sent to the line at
            # infinity and no ideal point is pulled back to a finite one.
            a, b, c, d = self._draw_general_matrix(rng)
            t1, t2 = rng.randint(-5, 5), rng.randint(-5, 5)
            affine = rng.random() < 0.5
            if affine:
                p = q = 0
            else:
                p, q = 0, 0
                while p == 0 and q == 0:
                    p, q = rng.randint(-3, 3), rng.randint(-3, 3)
            answer = "affine" if affine else "projective"
            matrix = f"[[{_fmt(a)},{_fmt(b)},{_fmt(t1)}],[{_fmt(c)},{_fmt(d)},{_fmt(t2)}],[{_fmt(p)},{_fmt(q)},1]]"
            question = _choice(
                rng,
                (
                    f"Which family is $M={matrix}$: affine or projective?",
                    f"$l∥m$ must stay parallel under $M={matrix}$. Name the family.",
                    f"Classify $M={matrix}$ by whether parallelism survives.",
                ),
            )
            steps = (
                _step(f"M={matrix}", "given"),
                _step(f"row3=({_fmt(p)},{_fmt(q)},1)", "extract"),
                _step(f"gate: (p,q)=(0,0) = {str(affine).lower()}", "gate"),
                _step(f"parallel_kept={str(affine).lower()}", "invariant"),
                _step(f"fam={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, problem_type=problem_type)

        if problem_type == "distance_euclidean":
            # AᵀA decides the whole conformal hierarchy in one computation:
            # I -> euclidean (lengths fixed), k²I with k>1 -> similarity
            # (lengths scale), anything else -> affine (lengths not even
            # scaled uniformly).
            lane = rng.choices(("euclidean", "similarity", "affine"), weights=(1, 1, 1), k=1)[0]
            if lane == "euclidean":
                a, b, c, d = _choice(rng, _ORTHOGONAL)
                answer = "Euclidean"
            elif lane == "similarity":
                u, v, _hyp = _choice(rng, _TRIPLES)
                a, b, c, d = u, -v, v, u
                answer = "similarity"
            else:
                a, b, c, d = self._draw_general_matrix(rng)
                answer = "affine"
            m00, m01, m11 = a * a + c * c, a * b + c * d, b * b + d * d
            scalar = m01 == 0 and m00 == m11
            matrix = _matrix(a, b, c, d)
            question = _choice(
                rng,
                (
                    f"Which family fixes $dist$ for $A={matrix}$: Euclidean, similarity, affine?",
                    f"$A={matrix}$. Classify it by what it does to $dist(P,Q)$.",
                    f"Use $AᵀA$ to name the family of $A={matrix}$.",
                ),
            )
            if not scalar:
                verdict = "AᵀA≠k²I"
            elif m00 == 1:
                verdict = "AᵀA=I"
            else:
                verdict = f"AᵀA={_fmt(m00)}I"
            steps = (
                _step(f"A={matrix}", "given"),
                _step("AᵀA=[[a²+c²,ab+cd],[ab+cd,b²+d²]]", "formula"),
                _step(
                    f"a²+c²={_par(a)}²+{_par(c)}²={_fmt(m00)},"
                    f"b²+d²={_par(b)}²+{_par(d)}²={_fmt(m11)},"
                    f"ab+cd={_fmt(a)}·{_par(b)}+{_fmt(c)}·{_par(d)}={_fmt(m01)}",
                    "entries",
                ),
                _step(f"AᵀA={_matrix(m00, m01, m01, m11)}", "result"),
                _step(f"{verdict}→fam={answer}", "gate"),
            )
            return _problem(question=question, steps=steps, answer=answer, problem_type=problem_type)

        if problem_type == "angle_similarity":
            # Same AᵀA=k²I computation, but the question asks for the RATIO,
            # which is a value rather than a family name. The triple keeps
            # k=c an exact integer.
            u, v, _hyp = _choice(rng, _TRIPLES)
            scale = rng.randint(1, 3)
            a, b, c, d = scale * u, -scale * v, scale * v, scale * u
            m00 = a * a + c * c
            ratio = isqrt(m00)
            answer = _fmt(ratio)
            matrix = _matrix(a, b, c, d)
            question = _choice(
                rng,
                (
                    f"$A={matrix}$ fixes angles. Find its length ratio $k$.",
                    f"Find $k$ with $|A·v|=k|v|$ for $A={matrix}$.",
                    f"$A={matrix}$ is a similarity. Compute $k$.",
                ),
            )
            steps = (
                _step(f"A={matrix}", "given"),
                _step(f"a²+c²={_par(a)}²+{_par(c)}²={_fmt(a * a)}+{_fmt(c * c)}={_fmt(m00)}", "column"),
                _step(f"ab+cd={_fmt(a)}·{_par(b)}+{_fmt(c)}·{_par(d)}={_fmt(a * b)}{signed(c * d)}=0", "orthogonality"),
                _step(f"AᵀA={_fmt(m00)}I=k²I", "result"),
                _step(f"k²={_fmt(m00)},k={answer}", "root"),
            )
            return _problem(question=question, steps=steps, answer=answer, problem_type=problem_type)

        if problem_type == "general_circle_mobius":
            # c≠0 is exactly what makes the map Mobius rather than affine, and
            # it is also what makes the image of a point a nontrivial rational.
            # Computing that image is the check that the map is not affine.
            while True:
                a, b, c, d = (rng.randint(-6, 6) for _ in range(4))
                if c != 0 and a * d - b * c != 0:
                    break
            x = rng.randint(-6, 6)
            numerator = a * x + b
            denominator = c * x + d
            if denominator == 0:
                answer = "∞"
            else:
                answer = _fmt(Fraction(numerator, denominator))
            mobius = f"({_z_linear(a, b)})/({_z_linear(c, d)})"
            question = _choice(
                rng,
                (
                    f"$m(z)={mobius}$ maps generalized circles to generalized circles. Find $m({_fmt(x)})$.",
                    f"Apply the Mobius map $m(z)={mobius}$ to $z={_fmt(x)}$.",
                    f"For $m(z)={mobius}$, compute the image of ${_fmt(x)}$.",
                ),
            )
            if denominator == 0:
                final = f"m({_fmt(x)})={_fmt(numerator)}/0=∞"
            else:
                raw = f"{_fmt(numerator)}/{_par(denominator)}"
                final = f"m({_fmt(x)})={raw}" if raw == answer else f"m({_fmt(x)})={raw}={answer}"
            steps = (
                _step(f"m(z)={mobius},z={_fmt(x)}", "given"),
                _step(f"num={_fmt(a)}·{_par(x)}+{_par(b)}={_fmt(a * x)}{signed(b)}={_fmt(numerator)}", "numerator"),
                _step(f"den={_fmt(c)}·{_par(x)}+{_par(d)}={_fmt(c * x)}{signed(d)}={_fmt(denominator)}", "denominator"),
                _step(f"gate: c≠0 = true,den≠0 = {str(denominator != 0).lower()}", "gate"),
                _step(final, "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, problem_type=problem_type)

        if problem_type == "area_scale_affine":
            # |det A| is the affine invariant: every region's area scales by it.
            a, b, c, d = self._draw_general_matrix(rng)
            det = a * d - b * c
            answer = _fmt(abs(det))
            matrix = _matrix(a, b, c, d)
            question = _choice(
                rng,
                (
                    f"$A={matrix}$ acts affinely. Find the area scale factor.",
                    f"$area'=|det(A)|area$ with $A={matrix}$. Compute the factor.",
                    f"For $A={matrix}$, compute $|det(A)|$.",
                ),
            )
            steps = (
                _step(f"A={matrix}", "given"),
                _step("det(A)=ad−bc", "formula"),
                _step(f"ad={_fmt(a)}·{_par(d)}={_fmt(a * d)},bc={_fmt(b)}·{_par(c)}={_fmt(b * c)}", "product"),
                _step(f"det(A)={_fmt(a * d)}−{_par(b * c)}={_fmt(det)}", "result"),
                _step(f"area'=|det(A)|area,|det(A)|={answer}", "scale"),
            )
            return _problem(question=question, steps=steps, answer=answer, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")
