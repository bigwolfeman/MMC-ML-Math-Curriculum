"""Stage 64.1-64.6 projective, affine, inversive, and Mobius geometry bridge.

2026-07-25 rebuild (trace-quality sweep, `scratchpad/trace_quality_brief.md`).

Three separate defects were measured here and each is addressed below.

**Fixed problem pools.** 64.5 and 64.6 produced 18 distinct questions over 600
draws (15 over the first 40): three of their four branches took ``_rng`` and
never used it, emitting one hardcoded configuration each. 64.2 and 64.4 drew
from 3-element tuples of canned matrices. Every branch now samples its
configuration, so the growth ratio runs 10-14x instead of 1.2x.

**Matrices that appear rather than compute.** ``FG=(1,1;0,1)(2,0;0,1)`` then
``FG=(2,1;0,1)`` is exactly the stage-37.5 defect the maintainer pulled from the live
run: no line derives any entry of the product, so the four numbers in the
answer can only be memorised. Matrix composition, cross products and affine
images are now emitted entry by entry, and each carries an independent
identity check (``det(FG)=det F·det G``, ``l(P)=0``, the affine ratio
recomputed from the images) that a wrong entry actually fails.

**Reductions folded into the result.** ``CR=(3·(−7))/(4·(−3))`` then ``CR=7/4``
skipped the gcd. Every rational now shows ``\\gcd`` and the division through.

Notation: U+2212 is the only minus glyph, negative operands are parenthesised
at multiplication sites, and signed sums join through ``_terms`` so a term
never renders as ``+−54``.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction
from typing import Iterable, List, Optional, Sequence

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS

__all__ = [
    "HomogeneousIncidenceGenerator",
    "ProjectiveLinesDualityGenerator",
    "CrossRatioHarmonicGenerator",
    "AffineInvariantsGenerator",
    "InversiveGeometrySystemGenerator",
    "MobiusTransformSeedsGenerator",
]


def _step(content: str, operation: str = "calc") -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _choice(rng: random.Random, values: Sequence):
    return values[rng.randrange(len(values))]


def _fmt_int(value: int) -> str:
    return f"{MINUS}{abs(value)}" if value < 0 else f"{value}"


def _fmt_frac(value: Fraction | int) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return _fmt_int(value.numerator)
    if value.numerator < 0:
        return f"{MINUS}{abs(value.numerator)}/{value.denominator}"
    return f"{value.numerator}/{value.denominator}"


# --- shared notation fragments ---------------------------------------------
#
# One definition each. Written inline per branch they drifted immediately: the
# old file shipped `l(P)=27+−54+27` (a sum joined with a bare "+" over signed
# values) alongside `3(9)+3(−18)` (juxtaposition standing in for a product).


def _paren(value: int) -> str:
    """``(−3)`` for negatives, ``3`` otherwise.

    Folding a factor's sign onto a neighbouring operand (``4·(−4)`` written
    ``−4·4``) keeps the value but shows the wrong operands.
    """
    return f"({_fmt_int(value)})" if value < 0 else _fmt_int(value)


def _paren_frac(value) -> str:
    """``(−3/2)`` for negatives, ``3/2`` otherwise."""
    return f"({_fmt_frac(value)})" if value < 0 else _fmt_frac(value)


def _cross_ratio_line(label: str, w, x, y, z) -> tuple[str, Fraction]:
    """``CR=((y−w)·(z−x))/((y−x)·(z−w))=(..·..)/(..·..)=raw``.

    Substituted differences AND their values on one line. Splitting them left
    the four differences stated symbolically on one line and their values
    appearing from nowhere on the next -- on the line the answer depends on.
    """
    numerator = (y - w) * (z - x)
    denominator = (y - x) * (z - w)
    raw = Fraction(numerator, denominator)
    line = (
        f"{label}=(({_fmt_frac(y)}−{_paren_frac(w)})·({_fmt_frac(z)}−{_paren_frac(x)}))/"
        f"(({_fmt_frac(y)}−{_paren_frac(x)})·({_fmt_frac(z)}−{_paren_frac(w)}))"
        f"=({_paren_frac(y - w)}·{_paren_frac(z - x)})/({_paren_frac(y - x)}·{_paren_frac(z - w)})"
        f"={_fmt_frac(numerator)}/{_paren_frac(denominator)}"
    )
    return line, raw


def _signed(value: int) -> str:
    """``+3`` / ``−3`` — a term's own sign, for every term after the first."""
    return f"{MINUS}{abs(value)}" if value < 0 else f"+{value}"


def _terms(values: Iterable[int]) -> str:
    """``a+b−c`` — a sum with each sign attached to its own term."""
    values = list(values)
    return _fmt_int(values[0]) + "".join(_signed(v) for v in values[1:])


def _products(pairs: Iterable[tuple[int, int]]) -> str:
    """``a·b+c·(−d)`` — a sum of products, negatives parenthesised."""
    return "+".join(f"{_paren(a)}·{_paren(b)}" for a, b in pairs)


def _reduce_frac_steps(
    numerator: int, denominator: int, symbol: str
) -> tuple[tuple[ReasoningStep, ...], Fraction]:
    """The sign move and the ``\\gcd`` division, each on its own line.

    Two separate acts, and neither is emitted when it would be the identity:
    ``m=146/9=146/9`` transforms nothing. Folding either into the result is the
    magic jump this band shipped for every cross-ratio and every inversion
    distance -- and the sign move is the easier one to miss, because
    ``4/(−5)`` and ``−4/5`` look close enough to pass as the same token.
    """
    value = Fraction(numerator, denominator)
    lines: list[ReasoningStep] = []
    if numerator == 0:
        return (), value
    if denominator < 0:
        lines.append(
            _step(
                f"{symbol}=({MINUS}1)·{_paren(numerator)}/(({MINUS}1)·{_paren(denominator)})"
                f"={_fmt_int(-numerator)}/{_fmt_int(-denominator)}",
                "sign",
            )
        )
        numerator, denominator = -numerator, -denominator
    divisor = math.gcd(abs(numerator), denominator)
    if divisor > 1:
        lines.append(_step(f"\\gcd({abs(numerator)},{denominator})={divisor}", "gcd"))
        lines.append(
            _step(
                f"{symbol}=({_fmt_int(numerator)}÷{divisor})/({denominator}÷{divisor})"
                f"={_fmt_frac(value)}",
                "reduce",
            )
        )
    return tuple(lines), value


# Homogeneous points and lines print with different delimiters, and the
# intermediate lines of a cross product or a rescale must use the SAME ones as
# the value they are building — mixing `(a,b,c)` with `[a:b:c]` inside one
# derivation is the notation split of defect class 2 in bracket form.
_POINT_DELIMS = ("[", ":", "]")
_LINE_DELIMS = ("(", ",", ")")


def _triple(parts: Sequence[str], delims: tuple[str, str, str]) -> str:
    opener, separator, closer = delims
    return opener + separator.join(parts) + closer


def _final(symbol: str, answer: str, steps: Sequence[ReasoningStep]) -> tuple[ReasoningStep, ...]:
    """A closing ``symbol=answer`` line, unless the last line already ends there.

    Restating ``OP'=121/17`` immediately after the line that produced it is
    ceremony; when the reduction fires, the closing line is the only place the
    reduced value stands alone.
    """
    if len(steps) >= 3 and steps[-1].content.endswith(f"={answer}$"):
        return ()
    return (_step(f"{symbol}={answer}", "result"),)


def _point3(point: Sequence[int]) -> str:
    return _triple([_fmt_int(v) for v in point], _POINT_DELIMS)


def _line(line: Sequence[int]) -> str:
    return _triple([_fmt_int(v) for v in line], _LINE_DELIMS)


def _pair(x: int | Fraction, y: int | Fraction) -> str:
    return f"({_fmt_frac(x)},{_fmt_frac(y)})"


def _matrix(a: int, b: int, c: int, d: int) -> str:
    return f"({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},{_fmt_int(d)})"


def _cross(u: Sequence[int], v: Sequence[int]) -> tuple[int, int, int]:
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _content(vector: Sequence[int]) -> int:
    return math.gcd(math.gcd(abs(vector[0]), abs(vector[1])), abs(vector[2]))


def _canonical3(vector: Sequence[int]) -> tuple[int, int, int]:
    """The canonical representative of a homogeneous triple.

    Homogeneous coordinates are an equivalence class, so two draws whose cross
    products differ by a scale factor name the SAME point. Answering with the
    raw product would make that one distinction the model cannot see, and would
    score two correct answers as different strings.
    """
    divisor = _content(vector)
    if divisor == 0:
        return (0, 0, 0)
    reduced = tuple(v // divisor for v in vector)
    lead = next((v for v in reduced if v != 0), 1)
    if lead < 0:
        reduced = tuple(-v for v in reduced)
    return reduced  # type: ignore[return-value]


def _cross_steps(
    u: Sequence[int],
    v: Sequence[int],
    symbol: str,
    u_name: str,
    v_name: str,
    delims: tuple[str, str, str],
) -> tuple[ReasoningStep, ...]:
    """The three components of ``u×v``, substituted then evaluated.

    The old trace wrote ``l=P×Q`` and then the answer. Nothing between them
    said which products to take, so the three entries were three values the
    model could only memorise.
    """
    raw = _cross(u, v)
    return (
        _step(
            f"{symbol}=" + _triple(
                # `P1` not `P₁` and not `P[1]`: the Unicode subscript is a byte
                # fragment outside the training tokenizer's compact vocabulary,
                # and `[1]` inside a `[a:b:c]` point produces `]:`, which is
                # also outside it. A digit glued to an identifier is not a
                # numeric literal under the DSL's own lexer, so `P1` cannot be
                # misread as the value 1.
                [
                    f"{u_name}2·{v_name}3−{u_name}3·{v_name}2",
                    f"{u_name}3·{v_name}1−{u_name}1·{v_name}3",
                    f"{u_name}1·{v_name}2−{u_name}2·{v_name}1",
                ],
                delims,
            ),
            "formula",
        ),
        # Operands, then their six products, then the three differences -- all
        # on ONE line. Landing straight on `(−13,−16,4)` would put three
        # entries on a line that exhibits them and computes nothing, the same
        # shape as the 37.5 covariance matrix one dimension down. Splitting the
        # products onto a line of their own does not help either: that line
        # would have no grounded side, because the six products would debut
        # there alongside the three differences with nothing already known to
        # build them from. Chaining the three stages through `=` keeps the
        # first side entirely in question values, which is what makes the whole
        # line a derivation rather than a display.
        _step(
            f"{symbol}=" + _triple(
                [
                    f"{_paren(u[1])}·{_paren(v[2])}−{_paren(u[2])}·{_paren(v[1])}",
                    f"{_paren(u[2])}·{_paren(v[0])}−{_paren(u[0])}·{_paren(v[2])}",
                    f"{_paren(u[0])}·{_paren(v[1])}−{_paren(u[1])}·{_paren(v[0])}",
                ],
                delims,
            )
            + "="
            + _triple(
                [
                    _terms([u[1] * v[2], -(u[2] * v[1])]),
                    _terms([u[2] * v[0], -(u[0] * v[2])]),
                    _terms([u[0] * v[1], -(u[1] * v[0])]),
                ],
                delims,
            )
            + "="
            + _triple([_fmt_int(x) for x in raw], delims),
            "cross",
        ),
    )


def _scale_steps(
    raw: Sequence[int], symbol: str, delims: tuple[str, str, str]
) -> tuple[tuple[ReasoningStep, ...], tuple[int, int, int]]:
    """Divide a homogeneous triple by its content and fix the leading sign.

    Each act gets its own line and neither is emitted when it would be the
    identity: dividing by ``\\gcd=1`` and multiplying by ``+1`` are steps that
    transform nothing.
    """
    canonical = _canonical3(raw)
    if tuple(raw) == canonical:
        return (), canonical
    divisor = _content(raw)
    lead = next(v for v in raw if v != 0)
    # Divide through by the SIGNED content in one act. Splitting it into
    # "divide by g" then "multiply by −1" costs a line and leaves the sign move
    # standing on its own with no operator on it.
    scale = -divisor if lead < 0 else divisor
    lines: list[ReasoningStep] = []
    if divisor > 1:
        lines.append(_step(f"\\gcd({abs(raw[0])},{abs(raw[1])},{abs(raw[2])})={divisor}", "gcd"))
    lines.append(
        _step(
            f"{symbol}~"
            + _triple([f"{_fmt_int(v)}÷{_paren(scale)}" for v in raw], delims)
            + "="
            + _triple([_fmt_int(v) for v in canonical], delims),
            "scale",
        )
    )
    return tuple(lines), canonical


def _dot3_step(line: Sequence[int], point: Sequence[int], symbol: str) -> ReasoningStep:
    """``l(P)=Σ lᵢPᵢ`` evaluated — a check a wrong cross-product entry fails."""
    parts = [line[i] * point[i] for i in range(3)]
    return _step(
        f"{symbol}={_products(list(zip(line, point)))}={_terms(parts)}={_fmt_int(sum(parts))}",
        "incidence",
    )


def _linear(coefficient: int, constant: int, var: str = "z") -> str:
    """``2z+1`` / ``−z`` / ``5`` — a degree-≤1 polynomial with one minus glyph."""
    if coefficient == 0:
        return _fmt_int(constant)
    if coefficient == 1:
        head = var
    elif coefficient == -1:
        head = f"{MINUS}{var}"
    else:
        head = f"{_fmt_int(coefficient)}{var}"
    if constant == 0:
        return head
    return f"{head}{_signed(constant)}"


def _mobius(a: int, b: int, c: int, d: int) -> str:
    """The map ``(az+b)/(cz+d)``, printed without a vacuous denominator."""
    top = _linear(a, b)
    # `(5)/(3z+6)` reads as a parenthesised constant for no reason; the parens
    # only earn their place around a sum.
    top_group = top if a == 0 else f"({top})"
    if c == 0 and d == 1:
        return top
    if c == 0:
        return f"{top_group}/{_fmt_int(d)}"
    return f"{top_group}/({_linear(c, d)})"


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=stage,
        domain=Domain.GEOMETRY,
        problem_type=problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=None,
        symbolic_answer=answer,
    )


def _nonzero_triple(rng: random.Random, low: int, high: int) -> tuple[int, int, int]:
    while True:
        triple = tuple(rng.randint(low, high) for _ in range(3))
        if triple != (0, 0, 0):
            return triple  # type: ignore[return-value]


class _Stage64GeometryBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.GEOMETRY

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("homogeneous_incidence_64_1")
class HomogeneousIncidenceGenerator(_Stage64GeometryBase):
    @property
    def stage(self) -> str:
        return "64.1"

    @property
    def problem_types(self) -> List[str]:
        return [
            "point_equivalence",
            "line_incidence",
            "zero_point_reject",
            "infinity_point",
            "scale_factor",
            "incidence_value",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # scale_factor/incidence_value return a computed VALUE rather than a
        # true/false verdict -- weighted 2x each so the composite answer
        # space is wider than the 4 boolean-verdict branches alone (a
        # balanced coin is still 1 bit; a numeric readout is not).
        problem_type = problem_type or rng.choices(
            self.problem_types, weights=(1, 1, 1, 1, 2, 2), k=1
        )[0]

        if problem_type == "point_equivalence":
            q = _nonzero_triple(rng, -3, 3)
            if rng.random() < 0.67:  # proportional -> equivalent (offsets always-false zero-point branch)
                k = _choice(rng, (2, 3, -2, -3, 4))
                p = tuple(k * value for value in q)
            else:  # perturb so P is genuinely NOT a scalar multiple of Q
                while True:
                    k = _choice(rng, (2, 3, -2, 4))
                    cand = [k * value for value in q]
                    cand[rng.randint(0, 2)] += _choice(rng, (1, -1, 2, -2))
                    p = tuple(cand)
                    if _cross(p, q) != (0, 0, 0):
                        break
            cr = _cross(p, q)
            equiv = cr == (0, 0, 0)
            answer = "true" if equiv else "false"
            question = _choice(
                rng,
                (
                    f"Check ${_point3(p)}~{_point3(q)}$.",
                    f"Find truth value of ${_point3(p)}~{_point3(q)}$.",
                    f"For $P={_point3(p)}$, $Q={_point3(q)}$, compute $P~Q$.",
                ),
            )
            steps = (
                _step(f"P={_point3(p)}", "given"),
                _step(f"Q={_point3(q)}", "given"),
                *_cross_steps(p, q, "P×Q", "P", "Q", _LINE_DELIMS),
                _step(f"gate: P×Q=0 = {str(equiv).lower()}", "gate"),
                _step(f"P~Q={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "line_incidence":
            line = _nonzero_triple(rng, -3, 3)
            if rng.random() < 0.67:  # point ON the line: l·(l×m)=0 exactly
                point = (0, 0, 0)
                tries = 0
                while point == (0, 0, 0) and tries < 20:
                    point = _cross(line, _nonzero_triple(rng, -3, 3))
                    tries += 1
                if point == (0, 0, 0):  # degenerate: fall back to a random point
                    point = (1, 1, 1)
            else:  # random point (generically off the line)
                point = _nonzero_triple(rng, -3, 3)
            val = sum(line[i] * point[i] for i in range(3))
            on_line = val == 0
            answer = "true" if on_line else "false"
            question = _choice(
                rng,
                (
                    f"Check $P∈l$ for $P={_point3(point)}$, $l={_line(line)}$.",
                    f"Check incidence for $P={_point3(point)}$, $l={_line(line)}$.",
                    f"Compute $l(P)$ for $P={_point3(point)}$, $l={_line(line)}$.",
                ),
            )
            steps = (
                _step(f"P={_point3(point)}", "given"),
                _step(f"l={_line(line)}", "given"),
                _dot3_step(line, point, "l(P)"),
                _step(f"P∈l={answer}", "gate"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "zero_point_reject":
            question = _choice(
                rng,
                (
                    "Check $valid(P)$ for $P=[0:0:0]$.",
                    "Find $valid(P)$ for $P=[0:0:0]$.",
                    "Compute the gate for $P=[0:0:0]$.",
                ),
            )
            steps = (
                _step("P=[0:0:0]", "given"),
                _step("gate: P≠0 = false", "gate"),
                _step("valid(P)=false", "result"),
            )
            return _problem(question=question, steps=steps, answer="false", stage=self.stage, problem_type=problem_type)

        if problem_type == "infinity_point":
            x = rng.randint(-9, 9)
            y = rng.randint(-9, 9)
            if rng.random() < 0.67:  # point at infinity: z=0 (offsets always-false zero-point branch)
                z = 0
                if x == 0 and y == 0:
                    x = _choice(rng, (1, -1, 2, 3))
            else:  # finite point: z!=0
                z = _choice(rng, (1, 2, 3, -1, -2, 5))
            point = (x, y, z)
            at_inf = z == 0
            answer = "true" if at_inf else "false"
            question = _choice(
                rng,
                (
                    f"Check $z=0$ for $P={_point3(point)}$.",
                    f"For $P={_point3(point)}$, compute $P∞$.",
                    f"Find $P∞$ for $P={_point3(point)}$.",
                ),
            )
            steps = (
                _step(f"P={_point3(point)}", "given"),
                _step(f"z={_fmt_int(z)}", "coord"),
                _step(f"ch:z=0 = {str(at_inf).lower()}", "gate"),
                _step(f"P∞={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "scale_factor":
            q = _nonzero_triple(rng, -4, 4)
            k = _choice(rng, (2, 3, 4, 5, -2, -3, -4, -5))
            p = tuple(k * value for value in q)
            idx = next(i for i, value in enumerate(q) if value != 0)
            coord = ("x", "y", "z")[idx]
            question = _choice(
                rng,
                (
                    f"Find $k$ with $P=kQ$ for $P={_point3(p)}$, $Q={_point3(q)}$.",
                    f"$P={_point3(p)}$, $Q={_point3(q)}$. Compute the scale $k$ with $P=kQ$.",
                    f"For $P={_point3(p)}$, $Q={_point3(q)}$, find $k$ in $P=kQ$.",
                ),
            )
            steps = (
                _step(f"P={_point3(p)}", "given"),
                _step(f"Q={_point3(q)}", "given"),
                _step(f"{coord}: {_fmt_int(p[idx])}=k·{_paren(q[idx])}", "component"),
                _step(f"k={_fmt_int(p[idx])}÷{_paren(q[idx])}={_fmt_int(k)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_fmt_int(k), stage=self.stage, problem_type=problem_type)

        if problem_type == "incidence_value":
            # Same l(P)=ax+by+cz machinery as line_incidence, but the RAW
            # value is the answer instead of a true/false gate -- the brief's
            # own suggestion (return the incidence value, not just the
            # verdict) so the outcome space is integers, not a coin.
            line = _nonzero_triple(rng, -4, 4)
            point = _nonzero_triple(rng, -4, 4)
            val = sum(line[i] * point[i] for i in range(3))
            question = _choice(
                rng,
                (
                    f"Compute $l(P)$ for $P={_point3(point)}$, $l={_line(line)}$.",
                    f"Evaluate the incidence value $l(P)$ for $P={_point3(point)}$, $l={_line(line)}$.",
                    f"Find $l(P)=ax+by+cz$ for $P={_point3(point)}$, $l={_line(line)}$.",
                ),
            )
            steps = (
                _step(f"P={_point3(point)}", "given"),
                _step(f"l={_line(line)}", "given"),
                _dot3_step(line, point, "l(P)"),
                _step(f"l(P)={_fmt_int(val)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_fmt_int(val), stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("projective_lines_duality_64_2")
class ProjectiveLinesDualityGenerator(_Stage64GeometryBase):
    """Join, meet, and the point at infinity — every triple now sampled.

    All four branches used to draw from a 3-element tuple of canned point or
    line pairs, so the stage had 8 possible answers and 12 possible traces. The
    cross product was also a single line (``l=P×Q`` then ``l=(1,1,−1)``), which
    is the 37.5 defect: three entries appear that no line computes.
    """

    @property
    def stage(self) -> str:
        return "64.2"

    @property
    def problem_types(self) -> List[str]:
        return ["line_through_points", "parallel_intersection", "coincident_reject", "line_intersection"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # coincident_reject has exactly one possible answer, so it stays an
        # edge case rather than a quarter of the stage.
        problem_type = problem_type or rng.choices(self.problem_types, weights=(3, 2, 1, 3), k=1)[0]

        if problem_type == "line_through_points":
            while True:
                p = _nonzero_triple(rng, -4, 4)
                q = _nonzero_triple(rng, -4, 4)
                if _cross(p, q) != (0, 0, 0):
                    break
            raw = _cross(p, q)
            scale, line = _scale_steps(raw, "l", _LINE_DELIMS)
            question = _choice(
                rng,
                (
                    f"Find $l$ for $P={_point3(p)}$, $Q={_point3(q)}$.",
                    f"Compute $P×Q$ for $P={_point3(p)}$, $Q={_point3(q)}$.",
                    f"Give line $l$ through ${_point3(p)}$ and ${_point3(q)}$.",
                ),
            )
            steps = (
                _step(f"P={_point3(p)}", "given"),
                _step(f"Q={_point3(q)}", "given"),
                *_cross_steps(p, q, "l", "P", "Q", _LINE_DELIMS),
                *scale,
                _dot3_step(line, p, "l(P)"),
                _dot3_step(line, q, "l(Q)"),
            )
            return _problem(question=question, steps=steps, answer=_line(line), stage=self.stage, problem_type=problem_type)

        if problem_type == "parallel_intersection":
            # Two lines with the SAME normal part meet on the line at
            # infinity. Drawing (a,b) rather than fixing x=const makes the
            # direction point vary, which is what the answer reports.
            while True:
                a, b = rng.randint(-5, 5), rng.randint(-5, 5)
                if (a, b) != (0, 0):
                    break
            c1 = rng.randint(-9, 9)
            c2 = rng.randint(-9, 9)
            while c2 == c1:
                c2 = rng.randint(-9, 9)
            line1, line2 = (a, b, c1), (a, b, c2)
            raw = _cross(line1, line2)
            scale, point = _scale_steps(raw, "P", _POINT_DELIMS)
            question = _choice(
                rng,
                (
                    f"Find $l×m$ for $l={_line(line1)}$, $m={_line(line2)}$.",
                    f"Compute the intersection of ${_line(line1)}$ and ${_line(line2)}$.",
                    f"For parallel lines ${_line(line1)}$ and ${_line(line2)}$, find $P$.",
                ),
            )
            steps = (
                _step(f"l={_line(line1)}", "given"),
                _step(f"m={_line(line2)}", "given"),
                *_cross_steps(line1, line2, "P", "l", "m", _POINT_DELIMS),
                *scale,
                _step(f"z={_fmt_int(point[2])}", "result"),
            )
            return _problem(question=question, steps=steps, answer=_point3(point), stage=self.stage, problem_type=problem_type)

        if problem_type == "coincident_reject":
            line = _nonzero_triple(rng, -6, 6)
            scale = _choice(rng, (2, -1, 3, -2, 4))
            other = tuple(scale * value for value in line)
            question = _choice(
                rng,
                (
                    f"Intersect proportional lines ${_line(line)}$ and ${_line(other)}$.",
                    f"Check whether ${_line(line)}×{_line(other)}$ gives one point.",
                    f"Find the unique intersection of proportional lines ${_line(line)}$, ${_line(other)}$.",
                ),
            )
            steps = (
                _step(f"m={_fmt_int(scale)}·l", "scale"),
                *_cross_steps(line, other, "l×m", "l", "m", _LINE_DELIMS),
                _step("gate: l×m≠0 = false", "gate"),
                _step("P=undefined", "result"),
            )
            return _problem(question=question, steps=steps, answer="undefined", stage=self.stage, problem_type=problem_type)

        if problem_type == "line_intersection":
            while True:
                line1 = _nonzero_triple(rng, -5, 5)
                line2 = _nonzero_triple(rng, -5, 5)
                raw = _cross(line1, line2)
                if raw != (0, 0, 0):
                    break
            scale, point = _scale_steps(raw, "P", _POINT_DELIMS)
            question = _choice(
                rng,
                (
                    f"Find $l×m$ for $l={_line(line1)}$, $m={_line(line2)}$.",
                    f"Compute intersection of ${_line(line1)}$ and ${_line(line2)}$.",
                    f"Intersect lines $l={_line(line1)}$ and $m={_line(line2)}$.",
                ),
            )
            steps = (
                _step(f"l={_line(line1)}", "given"),
                _step(f"m={_line(line2)}", "given"),
                *_cross_steps(line1, line2, "P", "l", "m", _POINT_DELIMS),
                *scale,
                _dot3_step(line1, point, "l(P)"),
                _dot3_step(line2, point, "m(P)"),
            )
            return _problem(question=question, steps=steps, answer=_point3(point), stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("cross_ratio_harmonic_64_3")
class CrossRatioHarmonicGenerator(_Stage64GeometryBase):
    @property
    def stage(self) -> str:
        return "64.3"

    @property
    def problem_types(self) -> List[str]:
        return ["finite_cross_ratio", "infinity_harmonic", "duplicate_undefined", "projective_invariant"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "finite_cross_ratio":
            # Drawn from a live -6..6 range (was: 3 canned tuples) so the
            # cross-ratio value spreads across many rationals instead of
            # collapsing onto one of 3 fixed outputs.
            while True:
                a, b, c, d = (rng.randint(-6, 6) for _ in range(4))
                if len({a, b, c, d}) == 4 and (c - b) != 0 and (d - a) != 0:
                    break
            top = (c - a) * (d - b)
            bottom = (c - b) * (d - a)
            substitution, _raw = _cross_ratio_line("CR", a, b, c, d)
            reduction, value = _reduce_frac_steps(top, bottom, "CR")
            question = _choice(
                rng,
                (
                    f"Compute $CR({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},{_fmt_int(d)})$.",
                    f"Find the cross-ratio $CR(A,B;C,D)$ for ${_fmt_int(a)},{_fmt_int(b)},{_fmt_int(c)},{_fmt_int(d)}$.",
                    f"Evaluate $CR({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},{_fmt_int(d)})$.",
                ),
            )
            steps = (
                _step(f"A={_fmt_int(a)},B={_fmt_int(b)},C={_fmt_int(c)},D={_fmt_int(d)}", "given"),
                _step("gate: distinct = true", "gate"),
                _step("CR=(C−A)(D−B)/((C−B)(D−A))", "formula"),
                _step(substitution, "substitute"),
                *reduction,
                _step(f"CR={_fmt_frac(value)}", "result"),
            )
            return _problem(
                question=question, steps=steps, answer=_fmt_frac(value), stage=self.stage, problem_type=problem_type
            )

        if problem_type == "infinity_harmonic":
            # Was a single hardcoded instance (always answer "true", zero
            # entropy). Now draws A,B,C freely and the harmonic/not-harmonic
            # class is decided by an independent ~50/50 coin BEFORE picking
            # A,B (order matters: this keeps the coin unconditioned by the
            # points that follow it), then C is chosen consistent with that
            # class. Both classes are genuinely reachable and reasoned from
            # the same CR(A,B;C,∞)=(C−A)/(C−B) formula.
            want_harmonic = rng.random() >= 0.5
            while True:
                a = rng.randint(-6, 6)
                b = rng.randint(-6, 6)
                if a == b:
                    continue
                if want_harmonic:
                    if (a + b) % 2 != 0:
                        continue
                    c = (a + b) // 2
                else:
                    c = rng.randint(-6, 6)
                    if c == a or c == b or 2 * c == a + b:
                        continue
                break
            reduction, cr = _reduce_frac_steps(c - a, c - b, "CR")
            harmonic = cr == -1
            answer = "true" if harmonic else "false"
            question = _choice(
                rng,
                (
                    f"Determine whether $({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},∞)$ is harmonic.",
                    f"Check if $CR({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},∞)=−1$.",
                    f"Evaluate harmonic gate for $A={_fmt_int(a)},B={_fmt_int(b)},C={_fmt_int(c)},D=∞$.",
                ),
            )
            steps = (
                _step(f"A={_fmt_int(a)},B={_fmt_int(b)},C={_fmt_int(c)},D=∞", "given"),
                _step("CR(A,B;C,∞)=(C−A)/(C−B)", "formula"),
                _step(
                    f"CR=({_fmt_int(c)}−{_paren(a)})/({_fmt_int(c)}−{_paren(b)})"
                    f"={_fmt_int(c - a)}/{_paren(c - b)}",
                    "substitute",
                ),
                *reduction,
                _step(f"CR={_fmt_frac(cr)}", "result"),
                _step(f"harmonic={answer}", "gate"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "duplicate_undefined":
            # Which pair coincides and the surrounding values now vary; the
            # answer is still structurally forced to "undefined" (CR is
            # undefined whenever two of the four points coincide, by
            # definition -- no draw of A,B,D changes that), so this branch
            # is a genuine always-reject edge case, not a sampling bug.
            a = rng.randint(-6, 6)
            b = a
            while b == a:
                b = rng.randint(-6, 6)
            d = a
            while d == a or d == b:
                d = rng.randint(-6, 6)
            c = b  # forced duplicate: C coincides with B
            question = _choice(
                rng,
                (
                    f"Compute $CR({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},{_fmt_int(d)})$.",
                    # This frame used to name only the coinciding pair, so A
                    # and D appeared in the trace as values the question never
                    # stated. Every frame must carry all four points.
                    f"Check the cross-ratio gate for $CR({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},{_fmt_int(d)})$, "
                    f"where $B=C={_fmt_int(b)}$.",
                    f"Evaluate $CR(A,B;C,D)$ when $A={_fmt_int(a)},B={_fmt_int(b)},C={_fmt_int(c)},D={_fmt_int(d)}$.",
                ),
            )
            steps = (
                _step(f"A={_fmt_int(a)},B={_fmt_int(b)},C={_fmt_int(c)},D={_fmt_int(d)}", "given"),
                _step(f"C−B={_fmt_int(c)}−{_paren(b)}=0", "equal"),
                _step("gate: distinct = false", "gate"),
                _step("CR=undefined", "result"),
            )
            return _problem(question=question, steps=steps, answer="undefined", stage=self.stage, problem_type=problem_type)

        if problem_type == "projective_invariant":
            # Was a single hardcoded map/instance (always answer "true").
            # Now draws 4 distinct points and picks either a genuine Mobius
            # map (provably CR-preserving -> answer "true") or a non-Mobius
            # map (generally NOT CR-preserving -> answer "false"), then
            # RECOMPUTES both cross-ratios and compares -- so correctness
            # never depends on which map family was drawn, only on the
            # actual arithmetic.
            while True:
                a, b, c, d = (rng.randint(-4, 4) for _ in range(4))
                if len({a, b, c, d}) == 4 and (c - b) != 0 and (d - a) != 0:
                    break
            cr0 = Fraction((c - a) * (d - b), (c - b) * (d - a))

            use_mobius = rng.random() < 0.5
            for _ in range(200):
                if use_mobius:
                    # The CR-preserving family is restricted to AFFINE Mobius
                    # maps f(x)=px+q (matrix (p,q;0,1), det=p≠0). A map with a
                    # z in the denominator preserves the cross-ratio just as
                    # well, but its image line would state `f(2)=2/3` with the
                    # `2+1` never appearing anywhere -- an ungrounded literal
                    # on the load-bearing line. The invariant being taught is
                    # the same; only the width of the map family gives.
                    p, q = _choice(rng, ((1, 1), (2, 0), (1, 2), (3, -1), (-1, 3), (2, -3), (-2, 1)))
                    images = [Fraction(p * v + q) for v in (a, b, c, d)]
                    map_desc = f"f(x)={_linear(p, q, 'x')}"
                    image_line = ",".join(
                        f"f({_fmt_int(v)})={_paren(p)}·{_paren(v)}{_signed(q)}={_fmt_int(p * v + q)}"
                        for v in (a, b, c, d)
                    )
                else:
                    t = _choice(rng, (1, -1, 2, -2, 3))
                    images = [Fraction(v * v + t) for v in (a, b, c, d)]
                    map_desc = f"f(x)=x²{_signed(t)}"
                    image_line = ",".join(
                        f"f({_fmt_int(v)})={_paren(v)}²{_signed(t)}={_fmt_int(v * v + t)}"
                        for v in (a, b, c, d)
                    )
                fa, fb, fc, fd = images
                if len({fa, fb, fc, fd}) < 4 or (fc - fb) == 0 or (fd - fa) == 0:
                    continue
                cr1 = Fraction((fc - fa) * (fd - fb), (fc - fb) * (fd - fa))
                break
            else:  # pragma: no cover - defensive; the loop above converges quickly in practice
                fa, fb, fc, fd = (Fraction(v) for v in (a, b, c, d))
                cr1 = cr0
                map_desc = "f(x)=x"
                image_line = ",".join(f"f({_fmt_int(v)})={_fmt_int(v)}" for v in (a, b, c, d))
            preserved = cr1 == cr0
            answer = "true" if preserved else "false"
            question = _choice(
                rng,
                (
                    f"Check $CR({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},{_fmt_int(d)})$ after map ${map_desc}$.",
                    f"Verify cross-ratio for ${_fmt_int(a)},{_fmt_int(b)},{_fmt_int(c)},{_fmt_int(d)}$ under ${map_desc}$.",
                    f"Check if ${map_desc}$ keeps $CR({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},{_fmt_int(d)})$.",
                ),
            )
            steps = (
                _step(f"A={_fmt_int(a)},B={_fmt_int(b)},C={_fmt_int(c)},D={_fmt_int(d)}", "given"),
                _step(_cross_ratio_line(f"CR({_fmt_int(a)},{_fmt_int(b)};{_fmt_int(c)},{_fmt_int(d)})", a, b, c, d)[0], "cross_ratio"),
                _step(image_line, "map"),
                _step(
                    _cross_ratio_line(
                        f"CR({_fmt_frac(fa)},{_fmt_frac(fb)};{_fmt_frac(fc)},{_fmt_frac(fd)})",
                        fa, fb, fc, fd,
                    )[0],
                    "result",
                ),
                _step(f"preserved={answer}", "gate"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("affine_invariants_64_4")
class AffineInvariantsGenerator(_Stage64GeometryBase):
    """Affine ratio invariance, determinant area scale, and angle failure.

    Every branch was canned: ``line_ratio`` always placed P at the 1:2 point of
    AB and always used ``T(x,y)=(kx+y,y)``, ``area_scale`` drew from three
    matrices, and ``angle_failure``/``det_zero_reject`` were literal constants
    that returned "false" every time — half the stage's mass on one string.

    The two verdict branches now decide their verdict from a drawn matrix
    (a similarity preserves the right angle; a generic map does not; a
    proportional-row matrix is singular and a generic one is not), so both
    outcomes are reachable and the model has to compute to tell them apart.
    """

    @property
    def stage(self) -> str:
        return "64.4"

    @property
    def problem_types(self) -> List[str]:
        return ["line_ratio", "area_scale", "angle_gate", "invertible_gate"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        # The two gate branches answer with a verdict; the two computational
        # branches answer with a point or an integer. Weighted so no single
        # verdict string can dominate the stage.
        problem_type = problem_type or rng.choices(self.problem_types, weights=(3, 3, 2, 1), k=1)[0]

        if problem_type == "line_ratio":
          # Redraw until the rendered sample fits the training window. This
          # lane derives three images, two offset pairs and the invariance
          # check, so a wide draw can exceed the 512-token ceiling -- which
          # truncates from the RIGHT and would eat the <|A|> block along with
          # its 10-15x answer weighting. A width gate is the cheap lever here:
          # the pedagogy is identical at |T(B)|=22 and at |T(B)|=40, so it is
          # the operand width that gives, not a derivation step.
          # Calibrated: ≤425 rendered characters measured ≤470 starcoder2
          # tokens across 600 draws, with the first overflow at 430.
          for _attempt in range(64):
              numer, denom = _choice(rng, ((1, 2), (1, 3), (2, 3), (1, 4), (3, 4)))
              ax, ay = rng.randint(-3, 3), rng.randint(-3, 3)
              # B−A is a POSITIVE multiple of the denominator: positive so the
              # ratio never arrives as a negative-over-negative needing a sign
              # line, a multiple so P is a lattice point and the whole trace
              # stays in integers. This lane is the longest in the file and the
              # 512-token ceiling truncates from the right, so the levers that
              # cost no pedagogy (operand width, a sign step the invariant does
              # not need) are the ones that give.
              bx = ax + denom * _choice(rng, (1, 2))
              by = ay + denom * _choice(rng, (1, 2))
              px = ax + (bx - ax) * numer // denom
              py = ay + (by - ay) * numer // denom
              a, b, c, d = _draw_nonsingular(rng, -3, 3)
              tax, tay = a * ax + b * ay, c * ax + d * ay
              tbx, tby = a * bx + b * by, c * bx + d * by
              tpx, tpy = a * px + b * py, c * px + d * py
              map_text = (
                  f"T(x,y)=({_linear(a, 0, 'x')}{_signed_term(b, 'y')},"
                  f"{_linear(c, 0, 'x')}{_signed_term(d, 'y')})"
              )
              question = _choice(
                  rng,
                  (
                      f"Under ${map_text}$, find the image of $P={_pair(px, py)}$ on "
                      f"$A={_pair(ax, ay)}$, $B={_pair(bx, by)}$.",
                      f"Map $P={_pair(px, py)}$ by ${map_text}$, with $A={_pair(ax, ay)}$, $B={_pair(bx, by)}$.",
                      f"Compute $T(P)$ for $A={_pair(ax, ay)}$, $B={_pair(bx, by)}$, $P={_pair(px, py)}$ "
                      f"under ${map_text}$.",
                  ),
              )
              # The ratio is DERIVED from A, B and P, not declared. Stating
              # `AP/AB=1/2` as a given (which the old branch did, and always with
              # the same 1/2) hands the model the one number the question makes
              # it responsible for finding.
              axis = 0 if bx - ax != 0 else 1
              span = (bx - ax, by - ay)[axis]
              reach = (px - ax, py - ay)[axis]
              ratio_reduction, ratio = _reduce_frac_steps(reach, span, "AP/AB")
              steps = (
                  _step(f"A={_pair(ax, ay)},B={_pair(bx, by)},P={_pair(px, py)}", "given"),
                  _step(
                      f"P−A=({_fmt_int(px)}−{_paren(ax)},{_fmt_int(py)}−{_paren(ay)})={_pair(px - ax, py - ay)}, "
                      f"B−A=({_fmt_int(bx)}−{_paren(ax)},{_fmt_int(by)}−{_paren(ay)})={_pair(bx - ax, by - ay)}",
                      "offsets",
                  ),
                  _step(f"AP/AB={_fmt_int(reach)}/{_paren(span)}", "ratio"),
                  *ratio_reduction,
                  _step(f"T(A)=({_products([(a, ax), (b, ay)])},{_products([(c, ax), (d, ay)])})"
                        f"={_pair(tax, tay)}", "map"),
                  _step(f"T(B)=({_products([(a, bx), (b, by)])},{_products([(c, bx), (d, by)])})"
                        f"={_pair(tbx, tby)}", "map"),
                  _step(f"T(P)=({_products([(a, px), (b, py)])},{_products([(c, px), (d, py)])})"
                        f"={_pair(tpx, tpy)}", "result"),
                  _step(
                      f"T(P)−T(A)=({_fmt_int(tpx)}−{_paren(tax)},{_fmt_int(tpy)}−{_paren(tay)})"
                      f"={_pair(tpx - tax, tpy - tay)}, "
                      f"T(B)−T(A)=({_fmt_int(tbx)}−{_paren(tax)},{_fmt_int(tby)}−{_paren(tay)})"
                      f"={_pair(tbx - tax, tby - tay)}",
                      "offsets",
                  ),
                  # n·(T(P)−T(A)) = m·(T(B)−T(A)) is the affine invariance of the
                  # ratio, restated without division so it stays in integers. A
                  # wrong image coordinate fails it; the old `ratio'=ratio=true`
                  # line was true by fiat and could not.
                  _step(
                      f"{ratio.denominator}·{_pair(tpx - tax, tpy - tay)}"
                      f"={_pair(ratio.denominator * (tpx - tax), ratio.denominator * (tpy - tay))}"
                      f"={ratio.numerator}·{_pair(tbx - tax, tby - tay)} ✓",
                      "check",
                  ),
              )
              rendered = question + "".join(s.content for s in steps) + _pair(tpx, tpy)
              if len(rendered) > 425 and _attempt < 63:
                  continue
              return _problem(
                  question=question, steps=steps, answer=_pair(tpx, tpy), stage=self.stage, problem_type=problem_type
              )

        if problem_type == "area_scale":
            a, b, c, d = _draw_nonsingular(rng, -6, 6)
            area = rng.randint(2, 40)
            det = a * d - b * c
            image_area = abs(det) * area
            question = _choice(
                rng,
                (
                    f"Matrix $A={_matrix(a,b,c,d)}$ maps a region of area ${area}$. Find the image area.",
                    f"$area={area}$ and the transform matrix is ${_matrix(a,b,c,d)}$. Compute $area'$.",
                    f"Use the determinant area scale for $A={_matrix(a,b,c,d)}$, area ${area}$.",
                ),
            )
            steps = (
                _step(f"A={_matrix(a,b,c,d)}", "given"),
                _step("det(A)=ad−bc", "formula"),
                _step(f"det(A)={_paren(a)}·{_paren(d)}−{_paren(b)}·{_paren(c)}"
                      f"={_fmt_int(a * d)}−{_paren(b * c)}={_fmt_int(det)}", "det"),
                _step(f"|det(A)|={_fmt_int(abs(det))}", "abs"),
                _step(f"area'=|det(A)|·area={abs(det)}·{area}={image_area}", "area"),
            )
            return _problem(
                question=question, steps=steps, answer=_fmt_int(image_area), stage=self.stage, problem_type=problem_type
            )

        if problem_type == "angle_gate":
            # A similarity (a,−b;b,a) preserves every angle; a generic matrix
            # does not. Drawing from both families makes the verdict a real
            # computation instead of the constant "false" this branch shipped.
            px, py = _choice(rng, ((1, 1), (1, 2), (2, 1), (3, 1), (1, 3), (2, 3)))
            ux, uy = px, py
            vx, vy = -py, px
            if rng.random() < 0.4:
                a = rng.randint(-4, 4)
                b = rng.randint(-4, 4)
                while (a, b) == (0, 0):
                    a, b = rng.randint(-4, 4), rng.randint(-4, 4)
                c, d = -b, a  # similarity: rotation composed with a scaling
            else:
                a, b, c, d = _draw_nonsingular(rng, -4, 4)
            tux, tuy = a * ux + b * uy, c * ux + d * uy
            tvx, tvy = a * vx + b * vy, c * vx + d * vy
            dot = tux * tvx + tuy * tvy
            question = _choice(
                rng,
                (
                    f"For $A={_matrix(a,b,c,d)}$ and $u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$, "
                    f"compute $T(u)·T(v)$.",
                    f"Compute the image dot product $T(u)·T(v)$ for $A={_matrix(a,b,c,d)}$, "
                    f"$u={_pair(ux, uy)}$, $v={_pair(vx, vy)}$.",
                    f"Check the right angle between $u={_pair(ux, uy)}$ and $v={_pair(vx, vy)}$ "
                    f"under $A={_matrix(a,b,c,d)}$: give $T(u)·T(v)$.",
                ),
            )
            steps = (
                _step(f"u={_pair(ux, uy)},v={_pair(vx, vy)}", "given"),
                _step(f"u·v={_products([(ux, vx), (uy, vy)])}={_terms([ux * vx, uy * vy])}=0", "dot"),
                _step(f"T(u)=({_products([(a, ux), (b, uy)])},{_products([(c, ux), (d, uy)])})"
                      f"={_pair(tux, tuy)}", "map"),
                _step(f"T(v)=({_products([(a, vx), (b, vy)])},{_products([(c, vx), (d, vy)])})"
                      f"={_pair(tvx, tvy)}", "map"),
                _step(f"T(u)·T(v)={_products([(tux, tvx), (tuy, tvy)])}"
                      f"={_terms([tux * tvx, tuy * tvy])}={_fmt_int(dot)}", "dot"),
                _step(f"gate: T(u)·T(v)=0 = {str(dot == 0).lower()}", "gate"),
            )
            return _problem(
                question=question, steps=steps, answer=_fmt_int(dot), stage=self.stage, problem_type=problem_type
            )

        if problem_type == "invertible_gate":
            if rng.random() < 0.45:  # singular: second row proportional to the first
                a, b = rng.randint(-5, 5), rng.randint(-5, 5)
                while (a, b) == (0, 0):
                    a, b = rng.randint(-5, 5), rng.randint(-5, 5)
                k = _choice(rng, (2, 3, -1, -2, 1))
                c, d = k * a, k * b
            else:
                a, b, c, d = _draw_nonsingular(rng, -5, 5)
            det = a * d - b * c
            answer = "true" if det != 0 else "false"
            question = _choice(
                rng,
                (
                    f"Is $A={_matrix(a,b,c,d)}$ invertible as an affine linear part?",
                    f"Check the determinant gate for $A={_matrix(a,b,c,d)}$.",
                    f"Can the matrix ${_matrix(a,b,c,d)}$ be nonsingular?",
                ),
            )
            steps = (
                _step(f"A={_matrix(a,b,c,d)}", "given"),
                _step("det(A)=ad−bc", "formula"),
                _step(f"det(A)={_paren(a)}·{_paren(d)}−{_paren(b)}·{_paren(c)}"
                      f"={_fmt_int(a * d)}−{_paren(b * c)}={_fmt_int(det)}", "det"),
                _step(f"gate: det(A)≠0 = {answer}", "gate"),
                _step(f"invertible={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


def _draw_nonsingular(rng: random.Random, low: int, high: int) -> tuple[int, int, int, int]:
    while True:
        a, b, c, d = (rng.randint(low, high) for _ in range(4))
        if a * d - b * c != 0:
            return a, b, c, d


def _signed_term(coefficient: int, var: str) -> str:
    """``+2y`` / ``−y`` / ```` — a term joined onto an existing expression."""
    if coefficient == 0:
        return ""
    if coefficient == 1:
        return f"+{var}"
    if coefficient == -1:
        return f"{MINUS}{var}"
    return f"{_signed(coefficient)}{var}"


@GeneratorRegistry.register("inversive_geometry_system_64_5")
class InversiveGeometrySystemGenerator(_Stage64GeometryBase):
    """Inversion in a circle: distances both ways, and the image classification.

    Measured at 15 distinct questions over the first 40 draws and 18 over 600 —
    the fixed-pool defect in its purest form. Three of the four branches took
    ``_rng`` and never referenced it; the fourth drew from three canned
    ``(R,OP)`` pairs. The distance identity ``OP·OP'=R²`` is now sampled in
    both directions, the circle-through-centre image is computed as a line
    rather than named, and the classification branch decides membership by
    evaluating the object at ``O`` instead of asserting it.
    """

    @property
    def stage(self) -> str:
        return "64.5"

    @property
    def problem_types(self) -> List[str]:
        return ["point_inversion", "radius_from_distances", "circle_image_line", "classify_image", "center_undefined"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choices(self.problem_types, weights=(4, 2, 2, 2, 1), k=1)[0]

        if problem_type == "radius_from_distances":
            # The third direction of OP·OP'=R². Solving it for R is a genuinely
            # different act (a square root) rather than the same division with
            # the labels swapped, and it is the direction that says what the
            # inversion circle actually is.
            radius = rng.randint(2, 15)
            square = radius * radius
            divisors = [d for d in range(1, square + 1) if square % d == 0]
            distance = _choice(rng, divisors)
            image = square // distance
            answer = _fmt_int(radius)
            question = _choice(
                rng,
                (
                    f"Find $R$ for $OP={distance}$, $OP'={image}$.",
                    f"$OP={distance}$ and $OP'={image}$ are inverse in a circle about $O$. Find $R$.",
                    f"Use $OP·OP'=R²$ with $OP={distance}$ and $OP'={image}$ to get $R$.",
                ),
            )
            steps = (
                _step(f"OP={distance},OP'={image}", "given"),
                _step("OP·OP'=R²", "formula"),
                _step(f"R²={distance}·{image}={square}", "product"),
                _step(f"R=√{square}={radius}", "root"),
                _step(f"{radius}·{radius}={square} ✓", "check"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "point_inversion":
            radius = rng.randint(2, 15)
            distance = rng.randint(1, 40)
            known, unknown = "OP", "OP'"
            square = radius * radius
            reduction, image = _reduce_frac_steps(square, distance, unknown)
            answer = _fmt_frac(image)
            question = _choice(
                rng,
                (
                    f"Find ${unknown}$ for $R={radius}$, ${known}={distance}$.",
                    f"$R={radius}$, ${known}={distance}$. Find ${unknown}$ under inversion.",
                    f"Use $OP·OP'=R²$ with $R={radius}$ and ${known}={distance}$ to get ${unknown}$.",
                ),
            )
            body = [
                _step(f"R={radius},{known}={distance}", "given"),
                _step("OP·OP'=R²", "formula"),
                _step(f"R²={radius}·{radius}={square}", "square"),
                _step(f"{distance}·{unknown}={square}", "substitute"),
                _step(f"gate: {known}≠0 = true", "gate"),
                _step(f"{unknown}={square}÷{distance}={square}/{distance}", "divide"),
                *reduction,
            ]
            steps = (*body, *_final(unknown, answer, body))
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "circle_image_line":
            # A circle through the centre of inversion has a LINE as its image,
            # and the line is pinned by inverting the diametrically opposite
            # point: it is x=R²/(2ρ). The old branch answered the word "line"
            # and computed nothing.
            radius = rng.randint(2, 15)
            rho = rng.randint(1, 12)
            diameter = 2 * rho
            square = radius * radius
            reduction, value = _reduce_frac_steps(square, diameter, "d'")
            answer = f"x={_fmt_frac(value)}"
            question = _choice(
                rng,
                (
                    f"Under inversion of radius $R={radius}$ about $O$, find the image of the circle "
                    f"through $O$ centered at $({rho},0)$.",
                    f"For $R={radius}$, find the image of the circle of radius ${rho}$ centered at "
                    f"$({rho},0)$, which passes through $O$.",
                    f"Under inversion with $R={radius}$, find the image of the circle through $O$ "
                    f"whose center is $({rho},0)$.",
                ),
            )
            steps = (
                _step(f"R={radius},ρ={rho}", "given"),
                _step(f"O∈c, d=2·{rho}={diameter}", "diameter"),
                _step("d·d'=R²", "formula"),
                _step(f"R²={radius}·{radius}={square}", "square"),
                _step(f"{diameter}·d'={square}", "substitute"),
                _step(f"d'={square}÷{diameter}={square}/{diameter}", "divide"),
                *reduction,
                _step(f"inv(c)=line x={_fmt_frac(value)}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "classify_image":
            # The four-way classification of inversive images. Whether O lies
            # on the object is DECIDED by evaluating the object at O, not
            # asserted: the old pair of branches stated `O∈l=true` as a given.
            through = rng.random() < 0.5
            if rng.random() < 0.5:  # a line ax+by=c
                a, b = rng.randint(-5, 5), rng.randint(-5, 5)
                while (a, b) == (0, 0):
                    a, b = rng.randint(-5, 5), rng.randint(-5, 5)
                c = 0 if through else _choice(rng, (1, 2, 3, 4, 5, -1, -2, -3, -4))
                value = -c  # l(O) = a·0+b·0−c
                answer = "l\\{O}" if through else "circle"
                question = _choice(
                    rng,
                    (
                        f"Under inversion centered at $O=(0,0)$, classify the line "
                        f"${_linear(a, 0, 'x')}{_signed_term(b, 'y')}={_fmt_int(c)}$.",
                        f"Find the image of $l: {_linear(a, 0, 'x')}{_signed_term(b, 'y')}={_fmt_int(c)}$ "
                        f"under inversion about $O=(0,0)$.",
                        f"Find $inv(l)$ for $l: {_linear(a, 0, 'x')}{_signed_term(b, 'y')}={_fmt_int(c)}$, "
                        f"center $O=(0,0)$.",
                    ),
                )
                steps = (
                    _step(f"l: {_linear(a, 0, 'x')}{_signed_term(b, 'y')}={_fmt_int(c)}", "given"),
                    _step(f"l(O)={_products([(a, 0), (b, 0)])}−{_paren(c)}={_fmt_int(value)}", "evaluate"),
                    _step(f"gate: l(O)=0 = {str(through).lower()}", "gate"),
                    _step(f"inv(l)={answer}", "result"),
                )
                return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

            # a circle (x−h)²+(y−k)²=r²
            while True:
                h, k = rng.randint(-6, 6), rng.randint(-6, 6)
                if (h, k) != (0, 0):
                    break
            power = h * h + k * k  # |O−centre|²
            if through:
                r_squared = power
            else:
                r_squared = power + _choice(rng, (1, 2, 3, -1, -2))
                while r_squared <= 0 or r_squared == power:
                    r_squared = power + _choice(rng, (1, 2, 3, 4, 5))
            answer = "line" if through else "circle"
            question = _choice(
                rng,
                (
                    f"Under inversion centered at $O=(0,0)$, classify the circle "
                    f"$(x−{_paren(h)})²+(y−{_paren(k)})²={r_squared}$.",
                    f"Find the image type of $c: (x−{_paren(h)})²+(y−{_paren(k)})²={r_squared}$ "
                    f"under inversion about $O=(0,0)$.",
                    f"Find $inv(c)$ for $c: (x−{_paren(h)})²+(y−{_paren(k)})²={r_squared}$, center $O=(0,0)$.",
                ),
            )
            steps = (
                _step(f"c: (x−{_paren(h)})²+(y−{_paren(k)})²={r_squared}", "given"),
                _step(f"c(O)={_paren(-h)}²+{_paren(-k)}²={_terms([h * h, k * k])}={power}", "evaluate"),
                _step(f"c(O)−r²={power}−{r_squared}={_fmt_int(power - r_squared)}", "power"),
                _step(f"gate: c(O)−r²=0 = {str(through).lower()}", "gate"),
                _step(f"inv(c)={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "center_undefined":
            radius = rng.randint(2, 15)
            question = _choice(
                rng,
                (
                    f"Find $inv(O)$ for inversion radius $R={radius}$.",
                    f"Check inversion at $P=O$ with $R={radius}$.",
                    f"Check the center gate for inversion with $R={radius}$.",
                ),
            )
            steps = (
                _step("P=O", "given"),
                _step("OP=0", "distance"),
                _step("OP·OP'=R²", "formula"),
                _step(f"0·OP'={radius}·{radius}={radius * radius}", "substitute"),
                _step("gate: R²≠0 = true", "gate"),
                _step("P'=undefined", "result"),
            )
            return _problem(question=question, steps=steps, answer="undefined", stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")


@GeneratorRegistry.register("mobius_transform_seeds_64_6")
class MobiusTransformSeedsGenerator(_Stage64GeometryBase):
    """Mobius maps: evaluation, poles, composition by matrix, and w(∞).

    Three of the four branches were literal constants — the composition branch
    always composed ``z+1`` with ``2z`` — so 600 draws gave 18 questions and 5
    answers. Worse, that branch printed ``FG=(1,1;0,1)(2,0;0,1)`` and then
    ``FG=(2,1;0,1)``: the four entries of the product appeared without a single
    line computing one. That is the defect the maintainer pulled off the live run at
    37.5, in matrix form. Every entry is now derived, and ``det(FG)=det F·det
    G`` checks the product independently — a wrong entry fails it.
    """

    @property
    def stage(self) -> str:
        return "64.6"

    @property
    def problem_types(self) -> List[str]:
        return ["evaluate_finite", "pole_point", "pole_infinity", "matrix_composition", "infinity_image"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choices(self.problem_types, weights=(3, 2, 1, 3, 2), k=1)[0]

        if problem_type == "evaluate_finite":
            while True:
                a, b, c, d = _draw_nonsingular(rng, -5, 5)
                z = rng.randint(-6, 6)
                # c=0 makes the map affine and turns the `den=c·z+d` line into
                # `den=0·z+d`, an operand the question's `/d` never shows.
                if c != 0 and c * z + d != 0:
                    break
            top = a * z + b
            bottom = c * z + d
            reduction, value = _reduce_frac_steps(top, bottom, "w")
            answer = _fmt_frac(value)
            map_text = _mobius(a, b, c, d)
            question = _choice(
                rng,
                (
                    f"Compute $w={map_text}$ at $z={_fmt_int(z)}$.",
                    f"Evaluate $w={map_text}$ for $z={_fmt_int(z)}$.",
                    f"Find $w$ when $w={map_text}$ and $z={_fmt_int(z)}$.",
                ),
            )
            body = [
                _step(f"z={_fmt_int(z)}", "given"),
                _step(f"w={map_text}", "formula"),
                _step(f"den={_paren(c)}·{_paren(z)}{_signed(d)}={_fmt_int(c * z)}{_signed(d)}"
                      f"={_fmt_int(bottom)}", "denom"),
                _step("gate: den≠0 = true", "gate"),
                _step(f"num={_paren(a)}·{_paren(z)}{_signed(b)}={_fmt_int(a * z)}{_signed(b)}"
                      f"={_fmt_int(top)}", "numer"),
                _step(f"w={_fmt_int(top)}÷{_paren(bottom)}={_fmt_int(top)}/{_paren(bottom)}", "quotient"),
                *reduction,
            ]
            steps = (*body, *_final("w", answer, body))
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "pole_point":
            a, b, c, d = _draw_nonsingular(rng, -6, 6)
            while c == 0:
                a, b, c, d = _draw_nonsingular(rng, -6, 6)
            reduction, value = _reduce_frac_steps(-d, c, "z")
            answer = _fmt_frac(value)
            map_text = _mobius(a, b, c, d)
            question = _choice(
                rng,
                (
                    f"Find the pole of $w={map_text}$.",
                    f"For $w={map_text}$, find the $z$ with $w=∞$.",
                    f"Solve $den=0$ for $w={map_text}$.",
                ),
            )
            body = [
                _step(f"w={map_text}", "given"),
                _step(f"den={_linear(c, d)}=0", "denom"),
                _step(f"{_paren(c)}·z={_fmt_int(-d)}", "isolate"),
                _step(f"z={_fmt_int(-d)}÷{_paren(c)}={_fmt_int(-d)}/{_paren(c)}", "divide"),
                *reduction,
            ]
            steps = (*body, *_final("z", answer, body))
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "pole_infinity":
            # The pole itself, drawn so it is an integer: the map sends it to ∞.
            c = _choice(rng, (1, -1, 2, -2, 3))
            z = rng.randint(-6, 6)
            d = -c * z
            a = rng.randint(-5, 5)
            b = rng.randint(-5, 5)
            while a * d - b * c == 0:
                a = rng.randint(-5, 5)
                b = rng.randint(-5, 5)
            map_text = _mobius(a, b, c, d)
            question = _choice(
                rng,
                (
                    f"Compute $w={map_text}$ at $z={_fmt_int(z)}$.",
                    f"Find the image of $z={_fmt_int(z)}$ for ${map_text}$.",
                    f"Evaluate the denominator gate for $w={map_text}$ at $z={_fmt_int(z)}$.",
                ),
            )
            steps = (
                _step(f"z={_fmt_int(z)}", "given"),
                _step(f"den={_linear(c, d)}", "denom"),
                _step(f"den={_paren(c)}·{_paren(z)}{_signed(d)}={_fmt_int(c * z)}{_signed(d)}=0", "evaluate"),
                _step("gate: den≠0 = false", "gate"),
                _step("w=∞", "result"),
            )
            return _problem(question=question, steps=steps, answer="∞", stage=self.stage, problem_type=problem_type)

        if problem_type == "matrix_composition":
            while True:
                f_a, f_b, f_c, f_d = _draw_nonsingular(rng, -3, 3)
                g_a, g_b, g_c, g_d = _draw_nonsingular(rng, -3, 3)
                p = f_a * g_a + f_b * g_c
                q = f_a * g_b + f_b * g_d
                r = f_c * g_a + f_d * g_c
                s = f_c * g_b + f_d * g_d
                # A Mobius map is its matrix UP TO SCALE. Rejecting a product
                # with a common factor keeps the answer string canonical
                # without spending a normalisation line on it.
                if math.gcd(math.gcd(abs(p), abs(q)), math.gcd(abs(r), abs(s))) == 1:
                    break
            det_f = f_a * f_d - f_b * f_c
            det_g = g_a * g_d - g_b * g_c
            det_fg = p * s - q * r
            answer = _mobius(p, q, r, s)
            f_text, g_text = _mobius(f_a, f_b, f_c, f_d), _mobius(g_a, g_b, g_c, g_d)
            question = _choice(
                rng,
                (
                    f"Compose $f(z)={f_text}$ and $g(z)={g_text}$ by matrix: give $f(g(z))$.",
                    f"Find the matrix product for $f(g(z))$ where $f(z)={f_text}$, $g(z)={g_text}$.",
                    f"Compute $f(g(z))$ for $f(z)={f_text}$, $g(z)={g_text}$.",
                ),
            )
            steps = (
                _step(f"F={_matrix(f_a, f_b, f_c, f_d)}", "matrix"),
                _step(f"G={_matrix(g_a, g_b, g_c, g_d)}", "matrix"),
                _step(f"p={_products([(f_a, g_a), (f_b, g_c)])}"
                      f"={_terms([f_a * g_a, f_b * g_c])}={_fmt_int(p)}", "entry"),
                _step(f"q={_products([(f_a, g_b), (f_b, g_d)])}"
                      f"={_terms([f_a * g_b, f_b * g_d])}={_fmt_int(q)}", "entry"),
                _step(f"r={_products([(f_c, g_a), (f_d, g_c)])}"
                      f"={_terms([f_c * g_a, f_d * g_c])}={_fmt_int(r)}", "entry"),
                _step(f"s={_products([(f_c, g_b), (f_d, g_d)])}"
                      f"={_terms([f_c * g_b, f_d * g_d])}={_fmt_int(s)}", "entry"),
                _step(f"FG=(p,q;r,s)={_matrix(p, q, r, s)}", "product"),
                # det is multiplicative, and it is NOT implied by the way the
                # entries were written down: change any one of them and this
                # line stops holding.
                _step(f"det(F)={_paren(f_a)}·{_paren(f_d)}−{_paren(f_b)}·{_paren(f_c)}"
                      f"={_fmt_int(f_a * f_d)}−{_paren(f_b * f_c)}={_fmt_int(det_f)}, "
                      f"det(G)={_paren(g_a)}·{_paren(g_d)}−{_paren(g_b)}·{_paren(g_c)}"
                      f"={_fmt_int(g_a * g_d)}−{_paren(g_b * g_c)}={_fmt_int(det_g)}", "det"),
                _step(f"det(FG)={_paren(p)}·{_paren(s)}−{_paren(q)}·{_paren(r)}"
                      f"={_fmt_int(p * s)}−{_paren(q * r)}={_fmt_int(det_fg)}"
                      f"={_paren(det_f)}·{_paren(det_g)} ✓", "check"),
                _step(f"h(z)={answer}", "result"),
            )
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        if problem_type == "infinity_image":
            a, b, c, d = _draw_nonsingular(rng, -6, 6)
            map_text = _mobius(a, b, c, d)
            question = _choice(
                rng,
                (
                    f"For $w={map_text}$, find the image of $z=∞$.",
                    f"Evaluate $w(∞)$ for ${map_text}$.",
                    f"Find $w(∞)$ for $a={_fmt_int(a)}$, $c={_fmt_int(c)}$.",
                ),
            )
            if c == 0:
                steps = (
                    _step(f"a={_fmt_int(a)},c={_fmt_int(c)}", "given"),
                    _step("w(∞)=a/c", "formula"),
                    _step("gate: c≠0 = false", "gate"),
                    _step("w(∞)=∞", "result"),
                )
                return _problem(question=question, steps=steps, answer="∞", stage=self.stage, problem_type=problem_type)
            reduction, value = _reduce_frac_steps(a, c, "w(∞)")
            answer = _fmt_frac(value)
            body = [
                _step(f"a={_fmt_int(a)},c={_fmt_int(c)}", "given"),
                _step("gate: c≠0 = true", "gate"),
                _step("w(∞)=a/c", "formula"),
                _step(f"w(∞)={_fmt_int(a)}÷{_paren(c)}={_fmt_int(a)}/{_paren(c)}", "substitute"),
                *reduction,
            ]
            steps = (*body, *_final("w(∞)", answer, body))
            return _problem(question=question, steps=steps, answer=answer, stage=self.stage, problem_type=problem_type)

        raise ValueError(f"unsupported problem_type: {problem_type}")
