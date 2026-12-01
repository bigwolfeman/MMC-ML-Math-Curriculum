"""Stages 32 and 33 exact linear-algebra generators.

Rewritten under the 2026-07-19 teens-band trace grammar
(.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/band_C/F32-33-linear-algebra.md):

- Data is SAMPLED from rng ranges (the old builders ignored `_rng` entirely and
  drew from <=6 fixed instances per substage).
- Traces are built through :class:`Trace` and SHOW the arithmetic (matmul rows,
  cofactor minors, elimination, characteristic polynomial, Sylvester minors);
  the answer is a consequence, not delivered by a `prove_leaf:` line.
- The verifier data travels off-trace on ``Problem.cert_payload``; matrices are
  rendered as ``[[a,b],[c,d]]`` (no Python-repr tuple-of-strings serialization).
- Verdict lanes (eigenvector / diagonalization / positive-definite / span /
  independence / basis) reach BOTH outcomes by construction; reject lanes
  (incompatible matmul, singular inverse, inconsistent/nonunique system) fail
  the gate ON DATA.

Every trace carries a ``route:`` tactic atom (the strategy-trace validator
requires a route:/use: line); the question states all data the trace consumes.
"""

from __future__ import annotations

import base64
import json
import random
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from math import gcd as _gcd, isqrt
from typing import Optional

import olympiad_data.generators.trace_ops_assembly  # noqa: F401 (assembly ops)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.utils import exact_linear as xl

__all__: list[str] = []

_CASE_TYPES = ("edge", "zero", "singular", "boundary", "wide")
_EDGE_WEIGHT = 0.15


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def d(x) -> str:
    """Display one scalar with a unicode minus."""
    return xl.lit_scalar(x)


def _par(x) -> str:
    """Parenthesise a negative operand so its sign cannot fuse with an operator.

    `−5·−1` and `4·6+−8·0` are the shapes this prevents: they carry the right
    value while reading as a malformed expression, and `a−−b` appears nowhere
    in real mathematics.
    """
    rendered = xl.lit_scalar(x)
    return f"({rendered})" if rendered.startswith("−") else rendered


def _grp(x) -> str:
    """Bracket any operand that is not a bare non-negative integer.

    `3/2²` reads as 3/(2²) and `−4²` as −(4²) -- both false as written. A
    fraction or a negative must be bracketed before an exponent, and after an
    operator it is bracketed for the same reason `_par` brackets negatives.
    """
    rendered = xl.lit_scalar(x)
    return rendered if rendered.isdigit() else f"({rendered})"


# The 4 of `Δ=b²−4ac` and the 2 of `(−b±√Δ)/2a` are structural constants of the
# quadratic route, not data drawn from the problem: they are identical in every
# instance and carry no information the model must recover. 2 is already free
# corpus-wide (`_FREE_LITERALS`); 4 is granted per-stage rather than globally so
# that a stray 4 elsewhere in the corpus still has to be computed.
_QUADRATIC_CONSTANTS = (4,)


def _sgn(x) -> str:
    """An explicitly signed term for use inside a sum: `+3` / `−3`.

    Prevents `a+−b`, which `"+".join` over signed values produces.
    """
    rendered = xl.lit_scalar(x)
    return rendered if rendered.startswith("−") else f"+{rendered}"


def _det_recheck(c1, c2, det) -> str:
    """An independently-computed check payload for a 2x2 column determinant.

    Swapping the columns must negate the determinant and does so through a
    different pair of products, so a slip in either one breaks the check --
    unlike `check: det=0 ✗`, which agrees with whatever the eval line printed.

    The swap degenerates when the two columns are identical: the products then
    coincide and the "check" re-runs the same multiplication. That case gets the
    difference instead, which is still an independent reason for dependence.
    """
    if list(c1) == list(c2):
        return (f"c1−c2=[{d(c1[0])}−{_par(c2[0])},{d(c1[1])}−{_par(c2[1])}]"
                f"=[0,0] → dependent ✗")
    return f"det[c2|c1]={d(c2[0])}·{_par(c1[1])}−{_par(c2[1])}·{_par(c1[0])}={d(-det)} ✓"


def _V(vec) -> str:
    return xl.lit_vector(vec)


def _M(mat) -> str:
    return xl.lit_matrix(mat)


def _P(vec) -> str:
    return xl.lit_point(vec)


def _ri(rng, lo=-9, hi=9, nz=False) -> int:
    while True:
        v = rng.randint(lo, hi)
        if not nz or v != 0:
            return v


def _rmat(rng, r, c, lo=-9, hi=9):
    return tuple(tuple(rng.randint(lo, hi) for _ in range(c)) for _ in range(r))


def _spin(q_core: str, surface: str, title: str, lane: str, rng: random.Random) -> str:
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Solve this {subject}. Values: {surface}.",
        f"{q_core} Here {surface}.",
        f"Work the exact case. {q_core} Data: {surface}.",
        f"Task ({subject}): {q_core} Setup: {surface}.",
        f"{q_core} Use the stated data: {surface}.",
        f"Compute exactly. {q_core} Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [
            f"Edge case — {q_core} Check the data: {surface}.",
            f"Degenerate {subject}: {q_core} Data: {surface}.",
        ]
    return rng.choice(variants)


# --------------------------------------------------------------------------
# Per-substage builders: (lane, rng) -> (q_core, surface, answer, data, steps_fn)
# --------------------------------------------------------------------------

def _b_vector_ops(lane, rng):  # 32.1
    v = [_ri(rng) for _ in range(3)]
    w = [_ri(rng) for _ in range(3)]
    c = _ri(rng, -5, 6)
    res = [v[i] + c * w[i] for i in range(3)]
    surface = f"v={_V(v)}, w={_V(w)}, c={d(c)}"
    ans = _V(res)
    data = {"family": "vector_affine", "v": [str(x) for x in v], "w": [str(x) for x in w], "scalar": str(c)}
    terms = ", ".join(f"{d(v[i])}+{d(c)}·{d(w[i])}={d(res[i])}" for i in range(3))

    def steps(qs):
        return (Trace(qs).given(surface).goal("v+c·w").route("vector_affine")
                .eval(terms).check(f"v+c·w={ans} ✓").answer(ans).build())
    return "Compute v+c·w componentwise.", surface, ans, data, steps


def _b_dot_norm(lane, rng):  # 32.2
    v = [_ri(rng) for _ in range(3)]
    w = [_ri(rng) for _ in range(3)]
    dot = sum(v[i] * w[i] for i in range(3))
    nsq = sum(x * x for x in v)
    res = dot + nsq
    surface = f"v={_V(v)}, w={_V(w)}"
    ans = d(res)
    data = {"family": "dot_plus_norm2", "v": [str(x) for x in v], "w": [str(x) for x in w]}
    # Split the two 3-term sums into (evaluate each product) then (add) so no
    # line fuses 3 products and a 2-term signed sum into one magic jump (the
    # 32.7 cofactor failure mode). dprod/nprod are the products evaluated.
    dexpr = "+".join(f"{d(v[i])}·{d(w[i])}" for i in range(3))
    dprod = "+".join(d(v[i] * w[i]) for i in range(3))
    nexpr = "+".join(f"{d(x)}·{d(x)}" for x in v)
    nprod = "+".join(d(x * x) for x in v)

    def steps(qs):
        return (Trace(qs).given(surface).goal("v·w+|v|²").route("dot_norm")
                .eval(f"v·w={dexpr}={dprod}")
                .eval(f"v·w={dprod}={d(dot)}")
                .eval(f"|v|²={nexpr}={nprod}")
                .eval(f"|v|²={nprod}={d(nsq)}")
                .rw(f"v·w+|v|²={d(dot)}+{d(nsq)}={ans}")
                .check(f"{d(dot)}+{d(nsq)}={ans} ✓").answer(ans).build())
    return "Compute v·w+|v|².", surface, ans, data, steps


def _b_matrix_affine(lane, rng):  # 32.3
    a = _rmat(rng, 2, 2)
    b = _rmat(rng, 2, 2)
    c = _ri(rng, -4, 5)
    res = [[a[i][j] + c * b[i][j] for j in range(2)] for i in range(2)]
    surface = f"A={_M(a)}, B={_M(b)}, c={d(c)}"
    ans = _M(res)
    data = {"family": "matrix_affine", "A": [[str(x) for x in r] for r in a],
            "B": [[str(x) for x in r] for r in b], "scalar": str(c)}

    def steps(qs):
        return (Trace(qs).given(surface).goal("A+c·B").route("matrix_affine")
                .eval(f"r1=[{d(a[0][0])}+{d(c)}·{d(b[0][0])},{d(a[0][1])}+{d(c)}·{d(b[0][1])}]=[{d(res[0][0])},{d(res[0][1])}]")
                .eval(f"r2=[{d(a[1][0])}+{d(c)}·{d(b[1][0])},{d(a[1][1])}+{d(c)}·{d(b[1][1])}]=[{d(res[1][0])},{d(res[1][1])}]")
                .check(f"A+c·B={ans} ✓").answer(ans).build())
    return "Compute A+c·B entrywise.", surface, ans, data, steps


def _b_matrix_multiply(lane, rng):  # 32.4
    if lane == "edge":  # incompatible dimensions
        a = _rmat(rng, 2, 3)
        b = _rmat(rng, 2, 2)  # cols(A)=3 != rows(B)=2
        surface = f"A={_M(a)}, B={_M(b)}"
        ans = "rejected:incompatible_dimensions"
        data = {"family": "matrix_multiply", "A": [[str(x) for x in r] for r in a], "B": [[str(x) for x in r] for r in b]}

        def steps(qs):
            return (Trace(qs).given(surface).goal("AB").route("matmul")
                    .gate(f"cols(A)=3≠rows(B)=2 ✗")
                    .check("dimensions incompatible ✗").answer(ans).build())
        return "Compute the matrix product AB.", surface, ans, data, steps

    a = _rmat(rng, 2, 2)
    b = _rmat(rng, 2, 2)
    res = [[sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    surface = f"A={_M(a)}, B={_M(b)}"
    ans = _M(res)
    data = {"family": "matrix_multiply", "A": [[str(x) for x in r] for r in a], "B": [[str(x) for x in r] for r in b]}

    def steps(qs):
        # One output entry per line (each a 2-term dot product) instead of two
        # dot products fused into one row line -- matmul is where the model
        # conflates entries, so keep each scalar isolated.
        return (Trace(qs).given(surface).goal("AB").route("matmul")
                .gate("cols(A)=2=rows(B) ✓")
                .eval(f"AB[0][0]={d(a[0][0])}·{d(b[0][0])}+{d(a[0][1])}·{d(b[1][0])}={d(res[0][0])}")
                .eval(f"AB[0][1]={d(a[0][0])}·{d(b[0][1])}+{d(a[0][1])}·{d(b[1][1])}={d(res[0][1])}")
                .eval(f"AB[1][0]={d(a[1][0])}·{d(b[0][0])}+{d(a[1][1])}·{d(b[1][0])}={d(res[1][0])}")
                .eval(f"AB[1][1]={d(a[1][0])}·{d(b[0][1])}+{d(a[1][1])}·{d(b[1][1])}={d(res[1][1])}")
                # Assemble the full matrix in the check (bracket format matches the
                # answer) so the answer's literals are grounded now that each entry
                # is derived on its own scalar line.
                .check(f"AB={_M(res)} ✓").answer(ans).build())
    return "Compute the matrix product AB.", surface, ans, data, steps


def _b_linear_system(lane, rng):  # 32.5
    # ax+by=e ; cx+dy=f
    while True:
        a, b, c, dd = (_ri(rng, -6, 6) for _ in range(4))
        det = a * dd - b * c
        if lane != "edge" and det != 0:
            x = _ri(rng, -6, 6)
            y = _ri(rng, -6, 6)
            e = a * x + b * y
            f = c * x + dd * y
            # The question is the ONE place the model reads the coefficients,
            # and it used to render them with raw Python ints: `-6x+-5y=-1`,
            # one line before the trace wrote `det=[−6·−1−−5·−5]`. 97% of draws
            # carried that split, so the model had to learn that `-` and `−`
            # name the same number on the load-bearing path to the answer, and
            # `+-5y` is not something anyone writes.
            surface = f"{d(a)}x{_sgn(b)}y={d(e)}, {d(c)}x{_sgn(dd)}y={d(f)}"
            ans = _P([x, y])
            data = {"family": "linear_system", "A": [[str(a), str(b)], [str(c), str(dd)]], "b": [str(e), str(f)]}

            xn = e * dd - b * f
            yn = a * f - e * c

            # `6x` hides the 6 from the literal extractor -- it skips a digit
            # followed by a word character so identifiers like `F1` never read
            # as numbers. The coefficients ARE stated in the question, so they
            # are declared rather than left to look ungrounded.
            coeffs = (a, b, c, dd, e, f)

            def steps(qs):
                # Split each Cramer solve into (numerator 2x2 det) then
                # (divide by det) so no line fuses 2 products, a subtraction and
                # a division into one scalar.
                #
                # The check verified the FIRST equation only. A pair satisfying
                # one equation of a 2x2 system is not the solution of the
                # system, so a wrong y that traded off against x passed. Both
                # equations are now multiplied out.
                return (Trace(qs, max_lines=11, strict_grounding=True,
                              extra_literals=coeffs)
                        .given(surface).goal("(x,y)").route("cramer")
                        .eval(f"det={d(a)}·{_par(dd)}−{_par(b)}·{_par(c)}={d(det)}")
                        .gate(f"det={d(det)}≠0 → unique")
                        .eval(f"Dx={d(e)}·{_par(dd)}−{_par(b)}·{_par(f)}={d(xn)}")
                        .eval(f"x={d(xn)}÷{_par(det)}={d(x)}")
                        .eval(f"Dy={d(a)}·{_par(f)}−{_par(e)}·{_par(c)}={d(yn)}")
                        .eval(f"y={d(yn)}÷{_par(det)}={d(y)}")
                        .check(f"{d(a)}·{_par(x)}+{_par(b)}·{_par(y)}={d(e)} ✓, "
                               f"{d(c)}·{_par(x)}+{_par(dd)}·{_par(y)}={d(f)} ✓")
                        .answer(ans).build())
            return "Solve the 2×2 linear system for (x,y).", surface, ans, data, steps
        if lane == "edge" and det == 0 and (a, b) != (0, 0):
            # dependent rows: row2 = k*row1 in A; choose consistent or not
            # pick e freely; f consistent => nonunique, else inconsistent
            e = _ri(rng, -6, 6)
            # find k with (c,dd)=k*(a,b); whichever column of row1 is nonzero
            # is the one that determines it, and it is also the column the
            # trace must divide to SHOW k rather than assert it.
            pivot = 0 if a != 0 else 1
            row1 = (a, b)
            row2 = (c, dd)
            k = Fraction(row2[pivot], row1[pivot])
            make_consistent = rng.random() < 0.5
            f = int(k * e) if (k * e).denominator == 1 and make_consistent else int(k * e) + rng.choice([1, 2])
            is_consistent = Fraction(f) == k * e
            if is_consistent and not (k * e).denominator == 1:
                continue
            surface = f"{d(a)}x{_sgn(b)}y={d(e)}, {d(c)}x{_sgn(dd)}y={d(f)}"
            residual = Fraction(f) - k * e
            coeffs = (a, b, c, dd, e, f)
            if is_consistent:
                ans = "rejected:nonunique_system"
                data = {"family": "linear_system", "A": [[str(a), str(b)], [str(c), str(dd)]], "b": [str(e), str(f)]}

                def steps(qs):
                    # `check: rank=1<2, consistent ✓` was the same constant
                    # string on every draw, and `row2=k·row1` cited a k that no
                    # line produced. Scaling the first equation's constant by
                    # the computed k must land exactly on the second's -- that
                    # is WHY the system is redundant, and it fails if k is wrong.
                    return (Trace(qs, strict_grounding=True, extra_literals=coeffs)
                            .given(surface).goal("(x,y)").route("cramer")
                            .eval(f"det={d(a)}·{_par(dd)}−{_par(b)}·{_par(c)}=0")
                            .gate("det=0 → not unique")
                            .eval(f"k={d(row2[pivot])}÷{_par(row1[pivot])}={d(k)}")
                            .eval(f"k·row1=[{_grp(k)}·{_par(a)},{_grp(k)}·{_par(b)}]={_V([c, dd])}=row2")
                            .check(f"{_grp(k)}·{_par(e)}={d(f)} → equations identical ✓")
                            .answer(ans).build())
                return "Solve the 2×2 linear system for (x,y).", surface, ans, data, steps
            ans = "rejected:inconsistent_system"
            data = {"family": "linear_system", "A": [[str(a), str(b)], [str(c), str(dd)]], "b": [str(e), str(f)]}

            def steps(qs):
                # The old line stopped at `0=f−k·e≠0` without ever evaluating
                # the difference, so the verdict rested on a quantity the trace
                # never produced. The residual now has a value.
                return (Trace(qs, strict_grounding=True, extra_literals=coeffs)
                        .given(surface).goal("(x,y)").route("cramer")
                        .eval(f"det={d(a)}·{_par(dd)}−{_par(b)}·{_par(c)}=0")
                        .gate("det=0 → not unique")
                        .eval(f"k={d(row2[pivot])}÷{_par(row1[pivot])}={d(k)}")
                        .eval(f"k·row1=[{_grp(k)}·{_par(a)},{_grp(k)}·{_par(b)}]={_V([c, dd])}=row2")
                        .eval(f"r={d(f)}−{_grp(k)}·{_par(e)}={d(residual)}")
                        .check(f"r={d(residual)}≠0 ✗ inconsistent").answer(ans).build())
            return "Solve the 2×2 linear system for (x,y).", surface, ans, data, steps


def _b_row_reduction(lane, rng):  # 32.6 rref of 2x2, named row op
    # Random 2x2 matrices are generically full-rank (rref=I). Inject rank-1
    # (dependent rows) ~52% so identity is a MINORITY (<0.55) rather than the
    # guessable dominant answer; full-rank instances still exercise rref=I.
    if rng.random() < 0.52:
        row1 = [_ri(rng, -6, 6, nz=True), _ri(rng, -6, 6)]
        k = _ri(rng, -3, 3, nz=True)
        a = (tuple(row1), (k * row1[0], k * row1[1]))
    else:
        while True:
            a = _rmat(rng, 2, 2)
            if a[0][0] != 0 and a[0][0] * a[1][1] - a[0][1] * a[1][0] != 0:
                break
    mat = xl.matrix(tuple(tuple(str(x) for x in r) for r in a))
    reduced, pivots = xl.rref(mat)
    surface = f"A={_M(a)}"
    ans = _M(reduced)
    data = {"family": "rref", "A": [[str(x) for x in r] for r in a]}
    k = Fraction(a[1][0], a[0][0])
    e = Fraction(a[1][1]) - k * Fraction(a[0][1])
    det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
    ratio = Fraction(a[0][1], a[0][0])  # R1 normalized by its pivot

    def steps(qs):
        # The whole reduction was one asserted line: `eval: rref=[[1,−1/2],[0,0]]`
        # with nothing producing it, and `check: pivots=(0,1) ✓` restating what
        # the assertion had just claimed. The elimination -- the only thing this
        # stage exists to teach -- was never on the page. `k=15/5=3` also fused
        # the multiplier, the row operation and the resulting row into one line.
        t = (Trace(qs, max_lines=12, strict_grounding=True)
             .given(surface).goal("rref(A)").route("row_reduce")
             .eval(f"k={d(a[1][0])}÷{_par(a[0][0])}={d(k)}")
             .eval(f"R2←R2−{_grp(k)}·R1=[{d(a[1][0])}−{_grp(k)}·{_par(a[0][0])},"
                   f"{d(a[1][1])}−{_grp(k)}·{_par(a[0][1])}]=[0,{d(e)}]")
             .eval(f"R1←R1÷{_par(a[0][0])}=[{d(a[0][0])}÷{_par(a[0][0])},"
                   f"{d(a[0][1])}÷{_par(a[0][0])}]=[1,{d(ratio)}]"))
        if e != 0:
            # Full rank: clear the second pivot, then the entry above it.
            t = (t.gate(f"[0,{d(e)}]≠[0,0] → rank=2")
                 .eval(f"R2←R2÷{_par(e)}=[0,1]")
                 .eval(f"R1←R1−{_grp(ratio)}·R2=[1,{d(ratio)}−{_grp(ratio)}·1]=[1,0]")
                 .rw(f"rref={_M(reduced)}")
                 # det is an INDEPENDENT reason the reduction had to end at I,
                 # and it fails if either product above was miscomputed.
                 .check(f"det={d(a[0][0])}·{_par(a[1][1])}−{_par(a[0][1])}·{_par(a[1][0])}"
                        f"={d(det)}≠0 → rref=I ✓"))
        else:
            t = (t.gate(f"[0,{d(e)}]=[0,0] → rank=1")
                 .rw(f"rref={_M(reduced)}")
                 # Scaling the reduced row back by the pivot must reproduce R1,
                 # so a wrong ratio breaks it. `pivots=(0,)` could not.
                 .check(f"{d(a[0][0])}·[1,{d(ratio)}]=[{d(a[0][0])},{d(a[0][1])}]=R1 ✓"))
        return t.answer(ans).build()
    return "Row-reduce A to reduced row echelon form.", surface, ans, data, steps


def _b_determinant(lane, rng):  # 32.7 (2x2 or 3x3 cofactor)
    if rng.random() < 0.5:
        a = _rmat(rng, 2, 2)
        det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
        surface = f"A={_M(a)}"
        ans = d(det)
        data = {"family": "determinant", "A": [[str(x) for x in r] for r in a]}

        def steps(qs):
            return (Trace(qs).given(surface).goal("det(A)").route("determinant")
                    .eval(f"det={d(a[0][0])}·{d(a[1][1])}−{d(a[0][1])}·{d(a[1][0])}={d(det)}")
                    .check(f"det={ans} ✓").answer(ans).build())
        return "Compute det(A).", surface, ans, data, steps
    a = _rmat(rng, 3, 3)
    m11 = a[1][1] * a[2][2] - a[1][2] * a[2][1]
    m12 = a[1][0] * a[2][2] - a[1][2] * a[2][0]
    m13 = a[1][0] * a[2][1] - a[1][1] * a[2][0]
    det = a[0][0] * m11 - a[0][1] * m12 + a[0][2] * m13
    surface = f"A={_M(a)}"
    ans = d(det)
    data = {"family": "determinant", "A": [[str(x) for x in r] for r in a]}

    # Decompose the cofactor combination: each signed term is its own single
    # multiplication (cofactor sign folded into the middle term), then the
    # three terms are summed one addition at a time. The old one-line
    # `det=a·M−b·M+c·M=<det>` fused three products and a 3-term signed sum into
    # a single magic jump the model mis-added (−120 for −130). t1+t2+t3 = det.
    t1 = a[0][0] * m11
    t2 = -a[0][1] * m12
    t3 = a[0][2] * m13
    s12 = t1 + t2

    def _pm(v: int) -> str:  # signed connector: "+42" / "−84" (unicode minus via d)
        return f"+{d(v)}" if v >= 0 else d(v)

    def steps(qs):
        return (Trace(qs, max_lines=13).given(surface).goal("det(A)").route("cofactor")
                .eval(f"M11={d(a[1][1])}·{d(a[2][2])}−{d(a[1][2])}·{d(a[2][1])}={d(m11)}")
                .eval(f"M12={d(a[1][0])}·{d(a[2][2])}−{d(a[1][2])}·{d(a[2][0])}={d(m12)}")
                .eval(f"M13={d(a[1][0])}·{d(a[2][1])}−{d(a[1][1])}·{d(a[2][0])}={d(m13)}")
                .eval(f"c1={d(a[0][0])}·{d(m11)}={d(t1)}")
                .eval(f"c2=−{d(a[0][1])}·{d(m12)}={d(t2)}")
                .eval(f"c3={d(a[0][2])}·{d(m13)}={d(t3)}")
                .rw(f"det={d(t1)}{_pm(t2)}={d(s12)}")
                .rw(f"det={d(s12)}{_pm(t3)}={d(det)}")
                .check(f"det={ans} ✓").answer(ans).build())
    return "Compute det(A) by cofactor expansion.", surface, ans, data, steps


def _b_inverse(lane, rng):  # 32.8
    if lane == "edge":  # singular
        # r1 must be nonzero: the zero matrix is singular for a reason the
        # row-dependency check below cannot exhibit (every multiple works).
        r1 = [_ri(rng, -6, 6), _ri(rng, -6, 6)]
        while r1 == [0, 0]:
            r1 = [_ri(rng, -6, 6), _ri(rng, -6, 6)]
        k = _ri(rng, 2, 4)
        pivot = 0 if r1[0] != 0 else 1
        a = [r1, [k * r1[0], k * r1[1]]]
        det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
        surface = f"A={_M(a)}"
        ans = "rejected:singular_matrix"
        data = {"family": "inverse2", "A": [[str(x) for x in r] for r in a]}

        def steps(qs):
            # `check: det=0 → no inverse ✗` restated the gate it followed. The
            # row dependency is an INDEPENDENT reason the matrix is singular,
            # and it fails if the det above was miscomputed.
            return (Trace(qs, strict_grounding=True)
                    .given(surface).goal("A⁻¹").route("inverse")
                    .eval(f"det={d(a[0][0])}·{_par(a[1][1])}−{_par(a[0][1])}·{_par(a[1][0])}=0")
                    .gate("det=0 ✗ → singular")
                    .eval(f"k={d(a[1][pivot])}÷{_par(r1[pivot])}={d(k)}")
                    .check(f"R2=[{d(k)}·{_par(r1[0])},{d(k)}·{_par(r1[1])}]"
                           f"={_V(a[1])} → rows dependent ✗")
                    .answer(ans).build())
        return "Compute the inverse A⁻¹.", surface, ans, data, steps
    while True:
        a = _rmat(rng, 2, 2)
        det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
        if det != 0:
            break
    inv = [[Fraction(a[1][1], det), Fraction(-a[0][1], det)], [Fraction(-a[1][0], det), Fraction(a[0][0], det)]]
    surface = f"A={_M(a)}"
    ans = _M(inv)
    data = {"family": "inverse2", "A": [[str(x) for x in r] for r in a]}

    def steps(qs):
        # The old trace collapsed the whole inverse into ONE `rw:` line: the
        # adjugate swap, two sign flips, four divisions and up to four
        # reductions to lowest terms, all between a single pair of `=`. 44% of
        # draws introduced a value no line computed (`[[−5/66,3/22],...]` --
        # where does 22 come from?). Its `check:` touched A⁻¹[0][0] alone, so a
        # wrong A⁻¹[1][1] passed on every single draw.
        #
        # Now: adjugate as its own rewrite (the swap and both sign flips
        # visible), one division per entry, and a check that multiplies out
        # BOTH diagonal entries of A·A⁻¹ -- which between them touch all four
        # entries of the answer, so no entry can be wrong and still verify.
        return (Trace(qs, max_lines=13, strict_grounding=True)
                .given(surface).goal("A⁻¹").route("inverse")
                .eval(f"det={d(a[0][0])}·{_par(a[1][1])}−{_par(a[0][1])}·{_par(a[1][0])}={d(det)}")
                .gate(f"det={d(det)}≠0 → invertible")
                .rw(f"adj(A)=[[{d(a[1][1])},−{_par(a[0][1])}],[−{_par(a[1][0])},{d(a[0][0])}]]"
                    f"=[[{d(a[1][1])},{d(-a[0][1])}],[{d(-a[1][0])},{d(a[0][0])}]]")
                .eval(f"A⁻¹[0][0]={d(a[1][1])}÷{_par(det)}={d(inv[0][0])}")
                .eval(f"A⁻¹[0][1]={d(-a[0][1])}÷{_par(det)}={d(inv[0][1])}")
                .eval(f"A⁻¹[1][0]={d(-a[1][0])}÷{_par(det)}={d(inv[1][0])}")
                .eval(f"A⁻¹[1][1]={d(a[0][0])}÷{_par(det)}={d(inv[1][1])}")
                .rw(f"A⁻¹={ans}")
                .check(f"AA⁻¹ diag=[{d(a[0][0])}·{_par(inv[0][0])}+{_par(a[0][1])}·{_par(inv[1][0])},"
                       f"{d(a[1][0])}·{_par(inv[0][1])}+{_par(a[1][1])}·{_par(inv[1][1])}]=[1,1] ✓")
                .answer(ans).build())
    return "Compute the inverse A⁻¹ of the 2×2 matrix.", surface, ans, data, steps


def _b_rank_nullity(lane, rng):  # 32.9
    # Cover all three rank classes (2x3 is generically rank 2): inject rank-1
    # (proportional rows) and rank-0 (zero) so nullity varies.
    r = rng.random()
    if r < 0.15:
        a = ((0, 0, 0), (0, 0, 0))
    elif r < 0.55:
        row1 = tuple(_ri(rng, -6, 6) for _ in range(3))
        while all(x == 0 for x in row1):
            row1 = tuple(_ri(rng, -6, 6) for _ in range(3))
        k = _ri(rng, -3, 3, nz=True)
        a = (row1, tuple(k * x for x in row1))
    else:
        a = _rmat(rng, 2, 3)
    mat = xl.matrix(tuple(tuple(str(x) for x in r) for r in a))
    _, pivots = xl.rref(mat)
    rank = len(pivots)
    nullity = 3 - rank
    surface = f"A={_M(a)}"
    ans = f"rank={rank},nullity={nullity}"
    data = {"family": "rank_nullity", "A": [[str(x) for x in r] for r in a]}
    # The three 2x2 minors decide the rank of a 2x3 outright: rank 2 iff any is
    # nonzero, else rank 1 iff A is nonzero, else rank 0. They are also the
    # components of r1 x r2, so the rank-2 branch gets a null vector for free.
    m01 = a[0][0] * a[1][1] - a[0][1] * a[1][0]
    m02 = a[0][0] * a[1][2] - a[0][2] * a[1][0]
    m12 = a[0][1] * a[1][2] - a[0][2] * a[1][1]
    null = (m12, -m02, m01)

    def steps(qs):
        # `eval: rref pivots=(0,1)` asserted the reduction that produced the
        # answer -- the rank arrived with nothing behind it -- and then
        # `check: rank+nullity=2+1=3` "verified" an identity that holds by
        # construction, because nullity had been DEFINED two lines earlier as
        # 3−rank. Neither line could fail on a wrong matrix.
        #
        # The minors decide the rank from the data, and the check exhibits a
        # concrete witness for the nullity: a nonzero null vector when the
        # nullity is 1, the row dependency when the rank is 1, and A itself
        # when the rank is 0.
        # The 3 of `nullity=3−rank` is the column count of A. It is visible in
        # every question -- as the shape of the matrix -- but only some `_spin`
        # variants carry the words "(3 columns)", so it is declared rather than
        # left to the wording of the draw.
        t = (Trace(qs, max_lines=12, strict_grounding=True, extra_literals=(3,))
             .given(surface).goal("rank,nullity").route("rank_nullity")
             .eval(f"m₀₁={d(a[0][0])}·{_par(a[1][1])}−{_par(a[0][1])}·{_par(a[1][0])}={d(m01)}")
             .eval(f"m₀₂={d(a[0][0])}·{_par(a[1][2])}−{_par(a[0][2])}·{_par(a[1][0])}={d(m02)}")
             .eval(f"m₁₂={d(a[0][1])}·{_par(a[1][2])}−{_par(a[0][2])}·{_par(a[1][1])}={d(m12)}"))
        if rank == 2:
            # Name the minor that decides it, rather than listing all three:
            # `[−33,106,68]` reads as the single value 33106 under the
            # thousands-comma convention, which is a literal no line computes.
            label, value = next((lab, val) for lab, val in
                                (("m₀₁", m01), ("m₀₂", m02), ("m₁₂", m12)) if val != 0)
            t = (t.gate(f"{label}={d(value)}≠0 → rank=2")
                 .rw("nullity=3−2=1")
                 .rw("n=[m₁₂,−m₀₂,m₀₁]")
                 .check(f"An=[{d(a[0][0])}·{_par(null[0])}+{_par(a[0][1])}·{_par(null[1])}"
                        f"+{_par(a[0][2])}·{_par(null[2])},"
                        f"{d(a[1][0])}·{_par(null[0])}+{_par(a[1][1])}·{_par(null[1])}"
                        f"+{_par(a[1][2])}·{_par(null[2])}]=[0,0] ✓"))
        elif rank == 1:
            # Every 2x3 of rank 1 has one row a multiple of the other; the
            # nonzero row is the base (either row may be the zero one).
            base = 0 if any(a[0]) else 1
            other = 1 - base
            pivot = next(i for i in range(3) if a[base][i] != 0)
            k = Fraction(a[other][pivot], a[base][pivot])
            t = (t.gate("m₀₁=m₀₂=m₁₂=0 → rank≤1")
                 .gate("A≠0 → rank=1")
                 .rw("nullity=3−1=2")
                 .eval(f"k={d(a[other][pivot])}÷{_par(a[base][pivot])}={d(k)}")
                 .check(f"R{other + 1}=[{_grp(k)}·{_par(a[base][0])},{_grp(k)}·{_par(a[base][1])},"
                        f"{_grp(k)}·{_par(a[base][2])}]={_V(list(a[other]))} ✓"))
        else:
            t = (t.gate("m₀₁=m₀₂=m₁₂=0 → rank≤1")
                 .gate("A=0 → rank=0")
                 .rw("nullity=3−0=3")
                 .check(f"A={_M(a)}=0 ✓"))
        return t.answer(ans).build()
    return "Compute the rank and nullity of A (3 columns).", surface, ans, data, steps


def _b_linear_image(lane, rng):  # 32.10
    a = _rmat(rng, 2, 2)
    x = [_ri(rng) for _ in range(2)]
    res = [a[0][0] * x[0] + a[0][1] * x[1], a[1][0] * x[0] + a[1][1] * x[1]]
    surface = f"A={_M(a)}, x={_V(x)}"
    ans = _V(res)
    data = {"family": "linear_image", "A": [[str(v) for v in r] for r in a], "x": [str(v) for v in x]}

    def steps(qs):
        return (Trace(qs).given(surface).goal("Ax").route("matvec")
                .eval(f"Ax[0]={d(a[0][0])}·{d(x[0])}+{d(a[0][1])}·{d(x[1])}={d(res[0])}")
                .eval(f"Ax[1]={d(a[1][0])}·{d(x[0])}+{d(a[1][1])}·{d(x[1])}={d(res[1])}")
                .check(f"Ax={ans} ✓").answer(ans).build())
    return "Compute the image Ax.", surface, ans, data, steps


def _b_span_membership(lane, rng):  # 32.11 verdict
    # Balance in-span vs not-in-span ~50/50. In R^2 two columns span all of R^2
    # UNLESS they are linearly dependent (det=0, span = a line), so a random
    # target is almost always in span -> old code emitted "yes" ~99%. To make a
    # genuine "no", build DEPENDENT columns and place the target OFF the line.
    # To force real membership solving (not a mere det check) we also emit
    # in-span cases with dependent columns + on-line targets, so det=0 appears
    # under BOTH verdicts and the model must compare ranks, not just check det.
    want_yes = rng.random() < 0.5
    if want_yes and rng.random() < 0.5:  # in span via independent columns (span=R^2)
        c1 = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5)]
        while True:
            c2 = [_ri(rng, -5, 5), _ri(rng, -5, 5, nz=True)]
            if c1[0] * c2[1] - c1[1] * c2[0] != 0:
                break
        s, t = _ri(rng, -3, 3), _ri(rng, -3, 3)
        target = [s * c1[0] + t * c2[0], s * c1[1] + t * c2[1]]
    else:  # dependent columns: c2 = k·c1, span = line through c1
        c1 = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5, nz=True)]
        k = _ri(rng, -3, 3, nz=True)
        c2 = [k * c1[0], k * c1[1]]
        if want_yes:  # target on the line: m·c1
            m = _ri(rng, -3, 3)
            target = [m * c1[0], m * c1[1]]
        else:  # target off the line: c1[0]·y − c1[1]·x != 0
            while True:
                target = [_ri(rng, -5, 5), _ri(rng, -5, 5)]
                if c1[0] * target[1] - c1[1] * target[0] != 0:
                    break
    cols = (xl.vector((str(c1[0]), str(c1[1]))), xl.vector((str(c2[0]), str(c2[1]))))
    inspan = xl.span_membership(cols, xl.vector((str(target[0]), str(target[1]))))
    # A bare yes/no is one bit, so a coin flip scores 50% on gen_em and the
    # metric cannot tell reasoning from luck. The answer now carries the
    # CERTIFICATE: the coefficients that express the target, or the determinant
    # that proves no such coefficients exist. Both are short strings graded by
    # the same exact match, and neither can be guessed.
    #
    # When the columns are dependent the coefficients are NOT unique
    # (t = m·c1 + 0·c2 = (m−k·j)·c1 + j·c2 for any j), which would be exactly
    # the unlearnable target noise this audit exists to remove. The convention
    # is therefore declared and enforced: a redundant c2 gets coefficient 0.
    _det = c1[0] * c2[1] - c1[1] * c2[0]
    if _det != 0:
        _s = Fraction(target[0] * c2[1] - target[1] * c2[0], _det)
        _u = Fraction(c1[0] * target[1] - c1[1] * target[0], _det)
        ans = f"yes,c=({d(_s)},{d(_u)})"
    elif inspan:
        ans = f"yes,c=({d(Fraction(target[0], c1[0]))},0)"
    else:
        ans = f"no,det_t={d(c1[0] * target[1] - c1[1] * target[0])}"
    surface = f"c1={_V(c1)}, c2={_V(c2)}, target={_V(target)}"
    data = {"family": "span_membership", "columns": [[str(v) for v in c1], [str(v) for v in c2]], "target": [str(v) for v in target]}
    det = c1[0] * c2[1] - c1[1] * c2[0]
    mark = "✓" if inspan else "✗"

    def steps(qs):
        # The old trace computed det[c1|c2] and then asserted
        #   eq_iff: solvable <- rank[c1|c2]=rank[c1|c2|target] {mark}
        # with NEITHER rank ever computed, and a check: line that restated it.
        # On the 77% of draws where det=0 that left one number in the trace and
        # both verdicts reachable from it -- measured 312 "no" vs 151 "yes" over
        # 600 seeds, i.e. a coin flip. `strict_grounding` cannot see this: the
        # answer is a word, so it carries no literal to ground.
        #
        # Both branches now compute a quantity whose VALUE decides the verdict.
        t = (Trace(qs, max_lines=11, strict_grounding=True)
             .given(surface).goal("target∈span?").route("span")
             .eval(f"det[c1|c2]={d(c1[0])}·{_par(c2[1])}−{_par(c1[1])}·{_par(c2[0])}={d(det)}"))
        if det != 0:
            # Independent columns span all of R^2, so membership is never in
            # doubt -- but the coefficients are, and exhibiting them turns a
            # foregone "yes" into a solve whose witness the check verifies.
            s_num = target[0] * c2[1] - target[1] * c2[0]
            u_num = c1[0] * target[1] - c1[1] * target[0]
            s, u = Fraction(s_num, det), Fraction(u_num, det)
            return (t.gate(f"det={d(det)}≠0 → unique (s,u)")
                    .eval(f"s=det[t|c2]÷det=({d(target[0])}·{_par(c2[1])}−{_par(target[1])}·{_par(c2[0])})"
                          f"÷{d(det)}={d(s_num)}÷{d(det)}={d(s)}")
                    .eval(f"u=det[c1|t]÷det=({d(c1[0])}·{_par(target[1])}−{_par(c1[1])}·{_par(target[0])})"
                          f"÷{d(det)}={d(u_num)}÷{d(det)}={d(u)}")
                    .check(f"{_par(s)}·c1+{_par(u)}·c2=[{d(s * c1[0] + u * c2[0])},"
                           f"{d(s * c1[1] + u * c2[1])}]={_V(target)} ✓")
                    .answer(ans).build())
        # Dependent columns: span is the line through c1 (the builder draws c1
        # with both components nonzero here), so target lies on it exactly when
        # it is parallel to c1 -- det[c1|target]=0. THAT is the deciding number.
        e = c1[0] * target[1] - c1[1] * target[0]
        t = (t.gate("det=0 → span=line(c1)")
             .eval(f"det[c1|t]={d(c1[0])}·{_par(target[1])}−{_par(c1[1])}·{_par(target[0])}={d(e)}")
             .eq_iff("t∈span ↔ det[c1|t]=0"))
        if inspan:
            # m debuted inside the check line, which strict grounding rightly
            # refused: the multiplier is exactly the thing being claimed.
            m = Fraction(target[0], c1[0])
            t = (t.eval(f"m=t₀÷c1₀={d(target[0])}÷{_par(c1[0])}={d(m)}")
                 .gate("c2 redundant → u=0")
                 .check(f"{_par(m)}·c1=[{d(m * c1[0])},{d(m * c1[1])}]={_V(target)} ✓"))
        else:
            t = t.check(f"det[c1|t]={d(e)}≠0 ✗")
        return t.answer(ans).build()
    return "Decide whether target is in span(c1,c2).", surface, ans, data, steps


def _b_independence(lane, rng):  # 33.1 verdict
    # Decide dependent/independent ~50/50 and CONSTRUCT the instance so it
    # genuinely has that outcome (the old else-branch could coincidentally be
    # dependent too, skewing "no" to 62%).
    c1 = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5)]
    if rng.random() < 0.5:  # dependent -> det=0 -> "no"
        # k IS the answer's witness under "no", so its range is the answer
        # space of that branch. Drawing from {−3..3}\{0} left 6 possible
        # answers -- better than the one bit it replaced, but still guessable
        # at ~1/6. There is no cost to widening it.
        k = _ri(rng, -9, 9, nz=True)
        c2 = [k * c1[0], k * c1[1]]
    else:  # independent -> det!=0 -> "yes" (resample until genuinely so)
        while True:
            c2 = [_ri(rng, -5, 5), _ri(rng, -5, 5, nz=True)]
            if c1[0] * c2[1] - c1[1] * c2[0] != 0:
                break
    det = c1[0] * c2[1] - c1[1] * c2[0]
    indep = det != 0
    # Verdict plus the witness that decides it (see 32.11). For "no" the
    # determinant is ALWAYS 0, so it certifies nothing and would be free to
    # guess -- the multiplier that exhibits the dependency is the real witness.
    dep_pivot = 0 if c1[0] != 0 else 1
    dep_k = None if indep else Fraction(c2[dep_pivot], c1[dep_pivot])
    ans = f"yes,det={d(det)}" if indep else f"no,k={d(dep_k)}"
    surface = f"c1={_V(c1)}, c2={_V(c2)}"
    data = {"family": "linear_independence", "columns": [[str(v) for v in c1], [str(v) for v in c2]]}
    mark = "✓" if indep else "✗"

    def steps(qs):
        # `check: det=0 ✗` restated the value the eval line above had just
        # printed -- it agreed with a miscomputed determinant exactly as
        # readily as with a correct one. Swapping the columns recomputes the
        # determinant by a different pair of products and must give −det, so a
        # slip in either product now breaks the check.
        t = (Trace(qs, strict_grounding=True)
             .given(surface).goal("independent?").route("independence")
             .eval(f"det[c1|c2]={d(c1[0])}·{_par(c2[1])}−{_par(c1[1])}·{_par(c2[0])}={d(det)}")
             .eq_iff(f"independent ↔ det≠0 {mark}"))
        if not indep:
            t = t.eval(f"k=c2{'₀' if dep_pivot == 0 else '₁'}÷c1{'₀' if dep_pivot == 0 else '₁'}"
                       f"={d(c2[dep_pivot])}÷{_par(c1[dep_pivot])}={d(dep_k)}")
        return t.check(_det_recheck(c1, c2, det)).answer(ans).build()
    return "Are the vectors c1, c2 linearly independent?", surface, ans, data, steps


def _b_basis_dimension(lane, rng):  # 33.2
    c1 = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5)]
    if rng.random() < 0.5:
        k = _ri(rng, -3, 3, nz=True)
        c2 = [k * c1[0], k * c1[1]]
    else:
        c2 = [_ri(rng, -5, 5), _ri(rng, -5, 5, nz=True)]
    det = c1[0] * c2[1] - c1[1] * c2[0]
    rank = 2 if det != 0 else (1 if any(c1) or any(c2) else 0)
    ans = f"{'basis' if rank == 2 else 'not_basis'},dim={rank}"
    surface = f"c1={_V(c1)}, c2={_V(c2)}"
    data = {"family": "basis_dimension", "columns": [[str(v) for v in c1], [str(v) for v in c2]]}
    mark = "✓" if rank == 2 else "✗"

    def steps(qs):
        # `rw: rank=2` asserted the rank the answer is built from, and
        # `check: dim=rank=2 ✓` restated the definition of dim -- it holds for
        # whatever number the line above happened to print, so it cannot fail.
        #
        # The rank now follows from the determinant by a gate, and the check
        # recomputes that determinant from the OTHER column order. det[c2|c1]
        # must be −det[c1|c2]; a slip in either product breaks it, so unlike
        # the old line this one can be wrong.
        return (Trace(qs, strict_grounding=True)
                .given(surface).goal("basis of R²?").route("basis")
                .eval(f"det[c1|c2]={d(c1[0])}·{_par(c2[1])}−{_par(c1[1])}·{_par(c2[0])}={d(det)}")
                .gate(f"det={d(det)}≠0 → rank=2" if det else f"det=0 → rank={rank}")
                .eq_iff(f"basis ↔ rank=2 {mark}")
                .check(_det_recheck(c1, c2, det)).answer(ans).build())
    return "Do c1, c2 form a basis of R²? Give the dimension of their span.", surface, ans, data, steps


def _b_change_basis(lane, rng):  # 33.3
    while True:
        b = _rmat(rng, 2, 2)
        det = b[0][0] * b[1][1] - b[0][1] * b[1][0]
        if det != 0:
            break
    c = [_ri(rng, -4, 4), _ri(rng, -4, 4)]
    x = [b[0][0] * c[0] + b[0][1] * c[1], b[1][0] * c[0] + b[1][1] * c[1]]
    surface = f"B={_M(b)}, x={_V(x)}"
    ans = _V(c)
    data = {"family": "change_basis", "B": [[str(v) for v in r] for r in b], "x": [str(v) for v in x]}

    n1 = x[0] * b[1][1] - b[0][1] * x[1]
    n2 = b[0][0] * x[1] - x[0] * b[1][0]

    def steps(qs):
        # `c1=(−4·7−−8·11)/20=3` is exactly the fused Cramer pattern `63270e7`
        # split apart for 32.5 -- two products, a subtraction and a division on
        # one line, with a sign fused onto the operator. The sweep never
        # reached 33.3. Numerator and quotient are now separate steps.
        #
        # `check: B·[x]_B=[..] ✓` restated the given x without multiplying
        # anything; it now recomputes Bc entry by entry, so a wrong coordinate
        # fails it.
        return (Trace(qs, max_lines=11, strict_grounding=True)
                .given(surface).goal("[x]_B").route("change_basis")
                .eval(f"det(B)={d(b[0][0])}·{_par(b[1][1])}−{_par(b[0][1])}·{_par(b[1][0])}={d(det)}")
                .gate(f"det={d(det)}≠0 → solve Bc=x")
                .eval(f"D₁={d(x[0])}·{_par(b[1][1])}−{_par(b[0][1])}·{_par(x[1])}={d(n1)}")
                .eval(f"c₁={d(n1)}÷{_par(det)}={d(c[0])}")
                .eval(f"D₂={d(b[0][0])}·{_par(x[1])}−{_par(x[0])}·{_par(b[1][0])}={d(n2)}")
                .eval(f"c₂={d(n2)}÷{_par(det)}={d(c[1])}")
                .check(f"Bc=[{d(b[0][0])}·{_par(c[0])}+{_par(b[0][1])}·{_par(c[1])},"
                       f"{d(b[1][0])}·{_par(c[0])}+{_par(b[1][1])}·{_par(c[1])}]={_V(x)} ✓")
                .answer(ans).build())
    return "Find the coordinates of x in the basis given by the columns of B.", surface, ans, data, steps


def _int_eig_matrix(rng):
    """Sample a 2x2 integer matrix with distinct integer eigenvalues, off-diagonal nonzero."""
    while True:
        a = _rmat(rng, 2, 2, -6, 6)
        if a[0][1] == 0 and a[1][0] == 0:
            continue
        tr = a[0][0] + a[1][1]
        det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
        disc = tr * tr - 4 * det
        if disc <= 0:
            continue
        r = isqrt(disc)
        if r * r != disc:
            continue
        if (tr + r) % 2 != 0:
            continue
        l1 = (tr - r) // 2
        l2 = (tr + r) // 2
        if l1 == l2:
            continue
        return a, tr, det, l1, l2


def _b_eigenvalues(lane, rng):  # 33.4 char poly, non-diagonal
    a, tr, det, l1, l2 = _int_eig_matrix(rng)
    surface = f"A={_M(a)}"
    ans = f"{d(l1)},{d(l2)}"
    data = {"family": "eigenvalues_2x2", "A": [[str(v) for v in r] for r in a]}

    disc = tr * tr - 4 * det
    root = isqrt(disc)
    assert root * root == disc and (l1, l2) == ((tr - root) // 2, (tr + root) // 2)

    def steps(qs):
        # `(λ−−2)(λ−6)=0` handed over both roots with no discriminant anywhere:
        # every draw asked the model to factor a quadratic by recognising the
        # answer. It also rendered `λ²−4λ+−12` and `(λ−−2)`, fusing a sign onto
        # an operator. The quadratic formula is the operation this stage exists
        # to teach, so it is now on the page.
        #
        # The Vieta check is kept verbatim -- it recomputes tr and det from the
        # roots, so it fails on a wrong root, and it was already the best check
        # in the band.
        return (Trace(qs, max_lines=12, strict_grounding=True,
                      extra_literals=_QUADRATIC_CONSTANTS)
                .given(surface).goal("eigenvalues").route("char_poly")
                .eval(f"tr={d(a[0][0])}{_sgn(a[1][1])}={d(tr)}")
                .eval(f"det={d(a[0][0])}·{_par(a[1][1])}−{_par(a[0][1])}·{_par(a[1][0])}={d(det)}")
                .rw(f"λ²−{_grp(tr)}·λ+{_grp(det)}=0")
                .eval(f"Δ={_grp(tr)}²−4·{_grp(det)}={d(disc)}")
                .eval(f"√{d(disc)}={d(root)}")
                .eval(f"λ₁=({d(tr)}−{d(root)})÷2={d(l1)}")
                .eval(f"λ₂=({d(tr)}+{d(root)})÷2={d(l2)}")
                .check(f"{d(l1)}{_sgn(l2)}={d(tr)} ✓, {d(l1)}·{_par(l2)}={d(det)} ✓")
                .answer(ans).build())
    return "Find the eigenvalues of A.", surface, ans, data, steps


def _b_eigenvector(lane, rng):  # 33.5 verdict
    a, tr, det, l1, l2 = _int_eig_matrix(rng)
    lam = rng.choice([l1, l2])
    # eigenvector for lam: (A-lam I) v = 0 -> v = [a01, lam-a00] (up to scale) if a01!=0
    ev = [a[0][1], lam - a[0][0]]
    if ev == [0, 0]:
        ev = [lam - a[1][1], a[1][0]]
    if rng.random() < 0.5:  # invalid v (decide is-eigenvector ~50/50)
        v = [ev[0] + _ri(rng, 1, 3), ev[1] + _ri(rng, -3, -1)]
        if v == ev:
            v = [ev[0] + 1, ev[1]]
    else:
        v = list(ev)
    av = [a[0][0] * v[0] + a[0][1] * v[1], a[1][0] * v[0] + a[1][1] * v[1]]
    lv = [lam * v[0], lam * v[1]]
    valid = (av == lv) and v != [0, 0]
    # Verdict plus witness (see 32.11): Av when the claim holds, and the
    # residual Av−λv when it does not. The residual is the counterexample --
    # it is precisely what disqualifies v -- and it is never guessable.
    residual = [av[0] - lv[0], av[1] - lv[1]]
    ans = f"yes,Av={_V(av)}" if valid else f"no,r={_V(residual)}"
    surface = f"A={_M(a)}, λ={d(lam)}, v={_V(v)}"
    data = {"family": "eigenvector", "A": [[str(x) for x in r] for r in a], "lambda_": str(lam), "v": [str(x) for x in v]}
    mark = "✓" if av == lv else "✗"

    def steps(qs):
        # One Av entry per line (each a 2-term dot); assemble the vector so the
        # eq_iff/check comparisons stay grounded (λv's scalar mults are trivial,
        # kept on one line).
        # `check: Av−λv=[0,4] ✗` printed the difference vector without ever
        # subtracting: on 28% of draws it introduced a value no line derived,
        # and it is the line the verdict rests on. The subtraction is now shown.
        return (Trace(qs, strict_grounding=True)
                .given(surface).goal("Av=λv?").route("eigenvector")
                .eval(f"Av[0]={d(a[0][0])}·{_par(v[0])}+{_par(a[0][1])}·{_par(v[1])}={d(av[0])}")
                .eval(f"Av[1]={d(a[1][0])}·{_par(v[0])}+{_par(a[1][1])}·{_par(v[1])}={d(av[1])}")
                .eval(f"Av={_V(av)}")
                .eval(f"λv=[{d(lam)}·{_par(v[0])},{d(lam)}·{_par(v[1])}]={_V(lv)}")
                .eq_iff(f"eigenvector ↔ {_V(av)}={_V(lv)} {mark}")
                .check(f"Av−λv=[{d(av[0])}−{_par(lv[0])},{d(av[1])}−{_par(lv[1])}]"
                       f"={_V(residual)} {mark}").answer(ans).build())
    return "Is v an eigenvector of A for eigenvalue λ?", surface, ans, data, steps


def _b_diagonalization(lane, rng):  # 33.6 verdict via A=PDP^-1
    while True:
        p = _rmat(rng, 2, 2, -4, 4)
        detp = p[0][0] * p[1][1] - p[0][1] * p[1][0]
        if detp == 0:
            continue
        l1, l2 = rng.randint(-4, 5), rng.randint(-4, 5)
        if l1 == l2:
            continue
        pm = xl.matrix(((str(p[0][0]), str(p[0][1])), (str(p[1][0]), str(p[1][1]))))
        dm = xl.matrix((("%d" % l1, "0"), ("0", "%d" % l2)))
        amat = xl.matmul(xl.matmul(pm, dm), xl.inverse2(pm))
        if all(x.denominator == 1 for row in amat for x in row):
            break
    a = [[int(amat[i][j]) for j in range(2)] for i in range(2)]
    dshow = [[l2, 0], [0, l1]] if rng.random() < 0.45 else [[l1, 0], [0, l2]]
    # AP vs P·D_show, compared column by column
    ap_c = [[a[i][0] * p[0][k] + a[i][1] * p[1][k] for i in range(2)] for k in range(2)]  # columns
    pd_c = [[p[i][0] * dshow[0][k] + p[i][1] * dshow[1][k] for i in range(2)] for k in range(2)]
    valid = ap_c == pd_c
    # Verdict plus witness (see 32.11). ap_c/pd_c are COLUMNS, so entry (i,j)
    # is ap_c[j][i]; the answer is rendered row-major like every other matrix
    # in the band.
    ap_rows = [[ap_c[j][i] for j in range(2)] for i in range(2)]
    resid_rows = [[ap_c[j][i] - pd_c[j][i] for j in range(2)] for i in range(2)]
    ans = f"yes,AP={_M(ap_rows)}" if valid else f"no,R={_M(resid_rows)}"
    surface = f"A={_M(a)}, P={_M(p)}, D={_M(dshow)}"
    data = {"family": "diagonalization", "A": [[str(x) for x in r] for r in a],
            "P": [[str(x) for x in r] for r in p], "D": [[str(dshow[i][j]) for j in range(2)] for i in range(2)]}
    mark = "✓" if valid else "✗"

    def steps(qs):
        # 85% of draws introduced a value no line computed: two full matrix
        # products (8 multiplications and 4 additions) were displayed as four
        # bare vectors, and `det(P)` was asserted in the gate that depends on
        # it. The verdict then rested on comparing numbers the model had no way
        # to produce -- strictly worse than the 33.5/33.10 defect `389f6c5`
        # fixed, in the stage that is supposed to teach the product.
        #
        # D is diagonal, so PD's columns are scalar multiples of P's columns;
        # that is the whole point of diagonalization and it is now visible.
        return (Trace(qs, max_lines=12, strict_grounding=True)
                .given(surface).goal("A=PDP⁻¹?").route("diagonalize")
                .eval(f"det(P)={d(p[0][0])}·{_par(p[1][1])}−{_par(p[0][1])}·{_par(p[1][0])}={d(detp)}")
                .gate(f"det(P)={d(detp)}≠0 → P invertible")
                .eval(f"AP c1=[{d(a[0][0])}·{_par(p[0][0])}+{_par(a[0][1])}·{_par(p[1][0])},"
                      f"{d(a[1][0])}·{_par(p[0][0])}+{_par(a[1][1])}·{_par(p[1][0])}]={_V(ap_c[0])}")
                .eval(f"AP c2=[{d(a[0][0])}·{_par(p[0][1])}+{_par(a[0][1])}·{_par(p[1][1])},"
                      f"{d(a[1][0])}·{_par(p[0][1])}+{_par(a[1][1])}·{_par(p[1][1])}]={_V(ap_c[1])}")
                .eval(f"PD c1=[{d(p[0][0])}·{_par(dshow[0][0])},{d(p[1][0])}·{_par(dshow[0][0])}]={_V(pd_c[0])}")
                .eval(f"PD c2=[{d(p[0][1])}·{_par(dshow[1][1])},{d(p[1][1])}·{_par(dshow[1][1])}]={_V(pd_c[1])}")
                .eq_iff(f"A=PDP⁻¹ ↔ AP=PD {mark}")
                .check(f"AP−PD=[[{d(ap_c[0][0])}−{_par(pd_c[0][0])},{d(ap_c[1][0])}−{_par(pd_c[1][0])}],"
                       f"[{d(ap_c[0][1])}−{_par(pd_c[0][1])},{d(ap_c[1][1])}−{_par(pd_c[1][1])}]]"
                       f"=[[{d(ap_c[0][0]-pd_c[0][0])},{d(ap_c[1][0]-pd_c[1][0])}],"
                       f"[{d(ap_c[0][1]-pd_c[0][1])},{d(ap_c[1][1]-pd_c[1][1])}]] {mark}")
                .answer(ans).build())
    return "Verify the claimed diagonalization A=PDP⁻¹.", surface, ans, data, steps


def _b_symmetric_eigenvalues(lane, rng):  # 33.13 correlation form A=[[1,r],[r,1]], rational eigenvalues
    # The old pool {2,4,5,8,10} yielded 15 distinct answers over the whole
    # stage. Widening the denominators costs nothing -- every 1-r/1+r pair is
    # still rational -- and takes the answer set out of guessing range.
    denom = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16, 20])
    num = rng.randint(1, denom - 1)
    if lane == "edge":  # the worked example A=[[1,3/4],[3/4,1]] -> 1/4, 7/4
        num, denom = 3, 4
    r = Fraction(num, denom)
    a = xl.matrix([[1, r], [r, 1]])
    l1, l2 = xl.eig_2x2_rational(a)  # 1-r, 1+r
    tr, det = a[0][0] + a[1][1], xl.det(a)
    surface = f"A={xl.lit_matrix(a)}"
    ans = f"{d(l1)},{d(l2)}"
    data = {"family": "eigenvalues_rational_2x2", "A": [[str(x) for x in row] for row in a]}

    def steps(qs):
        # `(s−1/2)(s−3/2)=0` delivered both roots by factorisation fiat: 100% of
        # draws introduced a numerator no line derived. `1−s=±r` is the solved
        # equation, so the two roots are one subtraction and one addition away
        # -- show them.
        #
        # Half the old check was ceremony: the trace of a correlation matrix is
        # 2 no matter what r is, so `l1+l2=2 ✓` could never fail. The product
        # half is real, and recomputing det from r makes it independent of the
        # roots being checked.
        rr = d(r)
        assert l1 == 1 - r and l2 == 1 + r, (l1, l2, r)
        return (Trace(qs, strict_grounding=True)
                .given(surface).goal("eigenvalues").route("char_poly")
                .rw(f"det(A−sI)=(1−s)²−({rr})²=0")
                .rw(f"1−s=±{rr}")
                .eval(f"s₁=1−{rr}={d(l1)}")
                .eval(f"s₂=1+{rr}={d(l2)}")
                .check(f"{d(l1)}·{d(l2)}=1−({rr})²={d(det)} ✓").answer(ans).build())
    return "Find the eigenvalues of A.", surface, ans, data, steps


_RATIONAL_EIG_POOL = (
    Fraction(0), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2),
    Fraction(2, 3), Fraction(3, 4), Fraction(1),
)
_UNIMODULAR_P = (((1, 1), (1, 2)), ((2, 1), (1, 1)), ((1, 2), (1, 1)), ((2, 3), (1, 2)))


def _b_rational_eigenvalues(lane, rng):  # 33.14 rational eigenvalues in [0,1] via A=PDP^-1
    l1, l2 = sorted(rng.sample(_RATIONAL_EIG_POOL, 2))
    p = rng.choice(_UNIMODULAR_P)
    pm = xl.matrix(p)
    a = xl.matmul(xl.matmul(pm, xl.diagonal([l1, l2])), xl.inverse2(pm))
    tr, det = a[0][0] + a[1][1], xl.det(a)
    surface = f"A={xl.lit_matrix(a)}"
    ans = f"{d(l1)},{d(l2)}"
    data = {"family": "eigenvalues_rational_2x2", "A": [[str(x) for x in row] for row in a]}

    disc = tr * tr - 4 * det
    root = xl.rational_sqrt(disc)
    assert root is not None and {l1, l2} == {(tr - root) / 2, (tr + root) / 2}, (disc, l1, l2)

    def steps(qs):
        # Two magic jumps in five lines: `det=3/4` asserted with no a·d−b·c
        # anywhere, and `(s−1/4)(s−2/3)=0` producing both roots by factorisation
        # fiat. 41% of draws carried a value nothing derived. The quadratic
        # formula over rationals is exact here by construction, so it can be
        # shown the same way 33.4 shows it over the integers.
        return (Trace(qs, max_lines=12, strict_grounding=True,
                      extra_literals=_QUADRATIC_CONSTANTS)
                .given(surface).goal("eigenvalues").route("char_poly")
                .eval(f"tr={d(a[0][0])}{_sgn(a[1][1])}={d(tr)}")
                .eval(f"det={_grp(a[0][0])}·{_grp(a[1][1])}−{_grp(a[0][1])}·{_grp(a[1][0])}={d(det)}")
                .rw(f"s²−{_grp(tr)}·s+{_grp(det)}=0")
                .eval(f"Δ={_grp(tr)}²−4·{_grp(det)}={d(disc)}")
                .eval(f"√{_grp(disc)}={d(root)}")
                .eval(f"s₁=({d(tr)}−{_grp(root)})÷2={d(l1)}")
                .eval(f"s₂=({d(tr)}+{_grp(root)})÷2={d(l2)}")
                .check(f"{d(l1)}{_sgn(l2)}={d(tr)} ✓, {d(l1)}·{_grp(l2)}={d(det)} ✓")
                .answer(ans).build())
    return "Find the eigenvalues of A.", surface, ans, data, steps


def _b_normalized_eigenvector(lane, rng):  # 33.15 normalize an eigenvector to unit length
    a, _tr, _det, l1, l2 = _int_eig_matrix(rng)
    lam = rng.choice([l1, l2])
    am = xl.matrix(a)
    ai, bi = xl.primitive_int_vector(xl.eigenvector_2x2(am, Fraction(lam)))
    n = ai * ai + bi * bi
    ans = xl.lit_unit_eigenvector(ai, bi)
    surface = f"A={_M(a)}, λ={d(lam)}"
    data = {"family": "normalized_eigenvector", "A": [[str(x) for x in r] for r in a], "lambda_": str(lam)}

    raw = xl.eigenvector_2x2(am, Fraction(lam))
    p, q = a[0][0] - lam, a[0][1]          # row 1 of A−λI
    r, s = a[1][0], a[1][1] - lam          # row 2 of A−λI

    def _sq(value) -> str:
        """`(−3)²`, never `−3²` -- the latter reads as −(3²)."""
        rendered = d(value)
        return f"{rendered}²" if not rendered.startswith("−") else f"({rendered})²"

    def steps(qs):
        # Three defects fixed here:
        #  - `(A−λI)v=0 → v=[4,−3]` produced the eigenvector with no visible
        #    solve. It is the whole point of the stage.
        #  - `‖v‖²=4²+−3²=25` renders `−3²`, which parses as 16−9=7, not 25.
        #    226 of 600 draws contained a line that is false as written.
        #  - `check: ‖v̂‖=1 ✓` was a constant string across every draw.
        t = (Trace(qs, max_lines=11, strict_grounding=True)
             .given(surface).goal("unit eigenvector").route("eigenvector")
             .eval(f"A−{_par(lam)}I=[[{d(a[0][0])}−{_par(lam)},{d(a[0][1])}],"
                   f"[{d(a[1][0])},{d(a[1][1])}−{_par(lam)}]]"
                   f"=[[{d(p)},{d(q)}],[{d(r)},{d(s)}]]"))
        # Mirror the branch `eigenvector_2x2` actually takes, so the rendered
        # row is the one that produced this vector.
        if q != 0:
            t = t.eval(f"{d(p)}x{_sgn(q)}y=0 → v=[{d(q)},{d(-p)}]")
        elif r != 0:
            t = t.eval(f"{d(r)}x{_sgn(s)}y=0 → v=[{d(-s)},{d(r)}]")
        else:  # diagonal: the eigenvector is an axis vector
            t = t.eval(f"[[{d(p)},0],[0,{d(s)}]]v=0 → v=[{d(ai)},{d(bi)}]")
        # `primitive_int_vector` divides by the gcd and fixes the sign so the
        # first nonzero component is positive. Both are real transformations,
        # so render them as one exact division rather than an arrow: dividing
        # by -gcd is precisely "reduce, then flip".
        if (raw[0], raw[1]) != (Fraction(ai), Fraction(bi)):
            ra, rb = int(raw[0]), int(raw[1])
            divisor = _gcd(abs(ra), abs(rb))
            if (ra // divisor, rb // divisor) != (ai, bi):
                divisor = -divisor
            t = t.eval(f"\\gcd({abs(ra)},{abs(rb)})={abs(divisor)} → "
                       f"v=[{d(ra)},{d(rb)}]÷{_par(divisor)}=[{d(ai)},{d(bi)}]")
        t = t.eval(f"‖v‖²={_sq(ai)}+{_sq(bi)}={n}")
        m = isqrt(n)
        if m * m == n:
            t = (t.rw(f"‖v‖=√{n}={m}")
                 .rw(f"v̂=[{d(ai)}÷{m},{d(bi)}÷{m}]={ans}"))
        else:
            t = t.rw(f"‖v‖=√{n} → v̂={ans}")
        # Av=λv is the DEFINITION, and it fails on a wrong eigenvector -- unlike
        # `‖v̂‖=1`, which holds for any unit vector whatsoever.
        av = (a[0][0] * ai + a[0][1] * bi, a[1][0] * ai + a[1][1] * bi)
        return (t.check(f"Av=[{d(a[0][0])}·{_par(ai)}+{_par(a[0][1])}·{_par(bi)},"
                        f"{d(a[1][0])}·{_par(ai)}+{_par(a[1][1])}·{_par(bi)}]"
                        f"=[{d(av[0])},{d(av[1])}]={_par(lam)}·v ✓")
                .answer(ans).build())
    return "Find a unit eigenvector of A for eigenvalue λ.", surface, ans, data, steps


def _b_projection(lane, rng):  # 33.7
    u = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5)]
    if u == [0, 0]:
        u = [1, 0]
    v = [_ri(rng, -5, 5), _ri(rng, -5, 5)]
    uu = u[0] * u[0] + u[1] * u[1]
    uv = u[0] * v[0] + u[1] * v[1]
    coef = Fraction(uv, uu)
    proj = [coef * u[0], coef * u[1]]
    surface = f"u={_V(u)}, v={_V(v)}"
    ans = _V(proj)
    data = {"family": "projection", "u": [str(x) for x in u], "v": [str(x) for x in v]}

    def steps(qs):
        # `proj=(uv/uu)·u=[...]` fused the reduction to lowest terms and both
        # scalar multiplications into one `=`, and `check: (v−proj)·u=0 ✓` was
        # the same constant string on all 200 audited draws -- it holds for the
        # correct projection and is written identically for a wrong one, so it
        # could never fail. Orthogonality is the DEFINING property here, so the
        # check now multiplies it out.
        return (Trace(qs, max_lines=11, strict_grounding=True)
                .given(surface).goal("proj_u(v)").route("projection")
                .eval(f"u·v={d(u[0])}·{_par(v[0])}+{_par(u[1])}·{_par(v[1])}={d(uv)}")
                .eval(f"u·u={d(u[0])}·{_par(u[0])}+{_par(u[1])}·{_par(u[1])}={d(uu)}")
                .eval(f"c={d(uv)}÷{_par(uu)}={d(coef)}")
                .eval(f"proj=[{_grp(coef)}·{_par(u[0])},{_grp(coef)}·{_par(u[1])}]={ans}")
                .check(f"(v−proj)·u=({d(v[0])}−{_grp(proj[0])})·{_par(u[0])}"
                       f"+({d(v[1])}−{_grp(proj[1])})·{_par(u[1])}=0 ✓")
                .answer(ans).build())
    return "Compute the orthogonal projection of v onto u.", surface, ans, data, steps


def _b_gram_schmidt(lane, rng):  # 33.8
    u1 = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5)]
    if u1 == [0, 0]:
        u1 = [1, 0]
    v2 = [_ri(rng, -5, 5), _ri(rng, -5, 5)]
    uu = u1[0] ** 2 + u1[1] ** 2
    uv = u1[0] * v2[0] + u1[1] * v2[1]
    coef = Fraction(uv, uu)
    u2 = [v2[0] - coef * u1[0], v2[1] - coef * u1[1]]
    surface = f"u1={_V(u1)}, v2={_V(v2)}"
    ans = _M([u1, u2])
    data = {"family": "gram_schmidt", "vectors": [[str(x) for x in u1], [str(x) for x in v2]]}

    def steps(qs):
        # This stage passed `strict_grounding` at 0% while hiding five
        # operations in one line -- the case that proves the gate is necessary
        # but not sufficient. `u2=v2−(uv/uu)·u1=[...]` performs a reduction, two
        # scalar multiplications and two subtractions between a single pair of
        # `=`; `u1·u1=26` was asserted outright even though the sibling stage
        # 33.7 computes that exact quantity one substage earlier; and
        # `check: u1·u2=0 ✓` was a constant string that cannot fail.
        return (Trace(qs, max_lines=11, strict_grounding=True)
                .given(surface).goal("u2=v2−proj_u1(v2)").route("gram_schmidt")
                .eval(f"u1·v2={d(u1[0])}·{_par(v2[0])}+{_par(u1[1])}·{_par(v2[1])}={d(uv)}")
                .eval(f"u1·u1={d(u1[0])}·{_par(u1[0])}+{_par(u1[1])}·{_par(u1[1])}={d(uu)}")
                .eval(f"c={d(uv)}÷{_par(uu)}={d(coef)}")
                .eval(f"c·u1=[{_grp(coef)}·{_par(u1[0])},{_grp(coef)}·{_par(u1[1])}]"
                      f"={_V([coef * u1[0], coef * u1[1]])}")
                .eval(f"u2=[{d(v2[0])}−{_grp(coef * u1[0])},{d(v2[1])}−{_grp(coef * u1[1])}]={_V(u2)}")
                .check(f"u1·u2={d(u1[0])}·{_grp(u2[0])}+{_par(u1[1])}·{_grp(u2[1])}=0 ✓")
                .answer(ans).build())
    return "Orthogonalize v2 against u1 (Gram-Schmidt).", surface, ans, data, steps


def _b_least_squares(lane, rng):  # 33.9 single-column A
    col = [_ri(rng, 1, 5), _ri(rng, 1, 5), _ri(rng, 1, 5)]
    b = [_ri(rng, -4, 6) for _ in range(3)]
    ata = sum(c * c for c in col)
    atb = sum(col[i] * b[i] for i in range(3))
    xhat = Fraction(atb, ata)
    surface = f"A={_M([[c] for c in col])}, b={_V(b)}"
    ans = d(xhat)
    data = {"family": "least_squares", "A": [[str(c)] for c in col], "b": [str(x) for x in b]}

    def steps(qs):
        # `rw: x̂=25/26=25/26` performed nothing whenever the fraction was
        # already in lowest terms -- and it taught that `rw:` may be a no-op,
        # which is worse than the wasted line. `÷` states the division that is
        # actually happening. The check multiplies back through instead of
        # asserting the product it is meant to verify.
        return (Trace(qs, strict_grounding=True)
                .given(surface).goal("x̂ min|Ax−b|").route("normal_eq")
                .eval(f"AᵀA={'+'.join(f'{d(c)}·{d(c)}' for c in col)}={d(ata)}")
                .eval(f"Aᵀb={'+'.join(f'{d(col[i])}·{_par(b[i])}' for i in range(3))}={d(atb)}")
                .gate(f"AᵀA={d(ata)}≠0 → ÷{d(ata)}")
                .eval(f"x̂={d(atb)}÷{d(ata)}={ans}")
                .check(f"AᵀA·x̂={d(ata)}·{_grp(xhat)}={d(atb)} ✓").answer(ans).build())
    return "Solve the least-squares normal equations for x̂.", surface, ans, data, steps


def _b_quadratic_form(lane, rng):  # 33.10
    a00 = _ri(rng, -5, 5)
    off = _ri(rng, -5, 5)
    a11 = _ri(rng, -5, 5)
    a = [[a00, off], [off, a11]]
    x = [_ri(rng, -4, 4), _ri(rng, -4, 4)]
    ax = [a00 * x[0] + off * x[1], off * x[0] + a11 * x[1]]
    res = x[0] * ax[0] + x[1] * ax[1]
    surface = f"A={_M(a)}, x={_V(x)}"
    ans = d(res)
    data = {"family": "quadratic_form", "A": [[str(v) for v in r] for r in a], "x": [str(v) for v in x]}

    def steps(qs):
        # One Ax entry per line (each a 2-term dot) instead of both fused, then
        # the final xᵀAx dot -- matches the per-entry style of 32.10.
        return (Trace(qs).given(surface).goal("xᵀAx").route("quadratic_form")
                .eval(f"Ax[0]={d(a00)}·{d(x[0])}+{d(off)}·{d(x[1])}={d(ax[0])}")
                .eval(f"Ax[1]={d(off)}·{d(x[0])}+{d(a11)}·{d(x[1])}={d(ax[1])}")
                .eval(f"xᵀAx={d(x[0])}·{d(ax[0])}+{d(x[1])}·{d(ax[1])}={d(res)}")
                .check(f"xᵀAx={ans} ✓").answer(ans).build())
    return "Compute the quadratic form xᵀAx.", surface, ans, data, steps


def _b_positive_definite(lane, rng):  # 33.11 verdict, Sylvester
    # Random symmetric 2x2 are almost never PD (needs a00>0 AND a00·a11>off²),
    # so uniform sampling collapsed to ~88% "no". Decide the outcome ~50/50 and
    # CONSTRUCT an instance that genuinely has it, so the model must run
    # Sylvester's criterion instead of guessing "no".
    if rng.random() < 0.5:  # build a genuinely positive-definite matrix
        off = _ri(rng, -3, 3)
        a00 = _ri(rng, 1, 6)
        a11_min = (off * off) // a00 + 1  # forces a00·a11 > off²  ⇒ m2 > 0
        a11 = rng.randint(a11_min, a11_min + 5)
    else:  # build a non-PD matrix (indefinite / negative / semidefinite)
        while True:
            a00 = _ri(rng, -4, 6)
            off = _ri(rng, -4, 4)
            a11 = _ri(rng, -4, 6)
            if not (a00 > 0 and a00 * a11 - off * off > 0):
                break
    a = [[a00, off], [off, a11]]
    m1 = a00
    m2 = a00 * a11 - off * off
    pd = m1 > 0 and m2 > 0
    # Verdict plus witness (see 32.11), uniform across both branches: the two
    # leading principal minors ARE Sylvester's criterion, so the pair certifies
    # the verdict either way. m2 requires the determinant, so the pair cannot be
    # read off the question.
    ans = f"{'yes' if pd else 'no'},m=({d(m1)},{d(m2)})"
    surface = f"A={_M(a)}"
    data = {"family": "positive_definite_2x2", "A": [[str(v) for v in r] for r in a]}
    g1 = "✓" if m1 > 0 else "✗"
    g2 = "✓" if m2 > 0 else "✗"

    def steps(qs):
        # The stage had no check at all -- it ended on `qed:`. Rearranging
        # Sylvester's second minor recomputes it through a different operation,
        # so a slip in the determinant now breaks the trace.
        return (Trace(qs, strict_grounding=True)
                .given(surface).goal("A≻0?").route("sylvester")
                .eval(f"m1=A[0][0]={d(m1)}")
                .eval(f"m2={d(a00)}·{_par(a11)}−{_par(off)}·{_par(off)}={d(m2)}")
                .gate(f"m1={d(m1)}>0 {g1}, m2={d(m2)}>0 {g2}")
                .check(f"m2+{_grp(off)}²={d(m2)}+{d(off * off)}={d(a00 * a11)}={d(a00)}·{_par(a11)} ✓")
                .qed(f"sylvester → A≻0 {'✓' if pd else '✗'}").answer(ans).build())
    return "Is A positive definite? (symmetric 2×2)", surface, ans, data, steps


def _b_stage32_assembly(lane, rng):  # 32.12 GENUINE 2-leaf assembly (honest C3)
    # Two independently-recomputed load-bearing leaves: L_det (determinant) and
    # L_rank (rank). Both feed the assembled answer; the oracle recomputes each
    # separately and emits one verified check per leaf, so proof_graph promotes
    # the two-leaf DAG to C3 (>=2 genuine leaves). Fits the 10-line budget.
    while True:
        a = _rmat(rng, 2, 2, -6, 6)
        if a != [[0, 0], [0, 0]]:
            break
    det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
    mat = xl.matrix(tuple(tuple(str(x) for x in r) for r in a))
    rank = xl.rank(mat)
    # A is nonzero by construction, so a 2x2 is full rank exactly when det != 0
    # and rank 1 otherwise. That makes L_rank derivable from L_det instead of
    # asserted -- the previous `lemma: L_rank rank=1` stated the second half of
    # the answer with nothing behind it.
    assert rank == (2 if det != 0 else 1), (a, det, rank)
    ans = f"det={d(det)},rank={rank}"
    surface = f"A={_M(a)}"
    data = {"family": "linear_assembly", "A": [[str(x) for x in r] for r in a],
            "leaves": ["L_det", "L_rank"], "answer": ans}

    def steps(qs):
        return (Trace(qs, max_lines=11, strict_grounding=True)
                .given(surface).goal("det,rank").route("assembly")
                .atom("lemma", f"L_det det={d(a[0][0])}·{_par(a[1][1])}−{_par(a[0][1])}·{_par(a[1][0])}={d(det)}")
                .atom("lemma", f"L_rank det={d(det)}≠0 → rank=2" if det else f"L_rank det=0 → rank={rank}")
                .atom("verified_by", "L_det <- linear_det_leaf")
                .atom("verified_by", "L_rank <- linear_rank_leaf")
                .atom("assemble", "target <- {L_det,L_rank}")
                .qed("assembled L_det,L_rank").answer(ans).build())
    return "Assemble det and rank of A.", surface, ans, data, steps


def _b_stage33_assembly(lane, rng):  # 33.12 GENUINE 2-leaf assembly (honest C3)
    # Two independently-recomputed load-bearing leaves: L_dim (rank/dimension)
    # and L_eig (eigenvalues via trace+determinant). The oracle recomputes each
    # separately and emits one verified check per leaf -> honest C3.
    a, tr, det, l1, l2 = _int_eig_matrix(rng)
    mat = xl.matrix(tuple(tuple(str(x) for x in r) for r in a))
    rank = xl.rank(mat)
    assert rank == (2 if det != 0 else 1), (a, det, rank)
    disc = tr * tr - 4 * det
    root = isqrt(disc)
    assert root * root == disc and (l1, l2) == ((tr - root) // 2, (tr + root) // 2)
    ans = f"dim={rank},eig={d(l1)},{d(l2)}"
    surface = f"A={_M(a)}"
    data = {"family": "linear_concept_assembly", "A": [[str(x) for x in r] for r in a],
            "leaves": ["L_dim", "L_eig"], "answer": ans}

    def steps(qs):
        # `lemma: L_eig tr=−4,det=−12→λ=−6,2` hid the trace, the determinant
        # AND both eigenvalues behind one arrow: 80% of draws introduced a value
        # nothing derived, in the stage whose whole purpose is to assemble
        # results the model already knows how to produce. Each leaf is now
        # computed before it is claimed.
        #
        # This is an assembly stage, so the quadratic formula is applied in one
        # step per root rather than re-deriving √Δ on its own line -- 33.4 and
        # 33.14 teach that decomposition, and abbreviating a mastered operation
        # is the intended behaviour here.
        return (Trace(qs, max_lines=15, strict_grounding=True,
                      extra_literals=_QUADRATIC_CONSTANTS)
                .given(surface).goal("dim,eigenvalues").route("assembly")
                .eval(f"tr={d(a[0][0])}{_sgn(a[1][1])}={d(tr)}")
                .eval(f"det={d(a[0][0])}·{_par(a[1][1])}−{_par(a[0][1])}·{_par(a[1][0])}={d(det)}")
                .atom("lemma", f"L_dim det={d(det)}≠0 → dim=2" if det else f"L_dim det=0 → dim={rank}")
                .eval(f"Δ={_grp(tr)}²−4·{_grp(det)}={d(disc)}")
                .eval(f"λ₁=({d(tr)}−√{d(disc)})÷2={d(l1)}")
                .eval(f"λ₂=({d(tr)}+√{d(disc)})÷2={d(l2)}")
                .atom("lemma", f"L_eig λ={d(l1)},{d(l2)}")
                .atom("verified_by", "L_dim <- linear_dim_leaf")
                .atom("verified_by", "L_eig <- linear_eig_leaf")
                .atom("assemble", "target <- {L_dim,L_eig}")
                .qed("assembled L_dim,L_eig").answer(ans).build())
    return "Assemble the dimension and eigenvalues of A.", surface, ans, data, steps


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str
    check_id: str
    builder: Callable


class _LinearAlgebraBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        # Honor an explicit ``seed=`` when the loader has not supplied ``_rng``.
        # Production passes ``_rng`` (unchanged); the ``seed=`` branch makes
        # tests/manual draws reproducible (the builders branch on rng.random()).
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        if problem_type is None:
            lane = "edge" if rng.random() < _EDGE_WEIGHT else "standard"
        elif problem_type in _CASE_TYPES:
            lane = "edge"
        elif problem_type == self._spec.problem_type:
            lane = "standard"
        else:
            raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")
        q_core, surface, answer, data, steps_fn = self._spec.builder(lane, rng)
        question = _spin(q_core, surface, self._spec.title, lane, rng)
        steps = steps_fn(question)
        payload = _payload({**data, "answer": answer, "stage": self._spec.stage})
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=Domain.ALGEBRA,
            problem_type=self._spec.problem_type if lane != "edge" else f"{self._spec.problem_type}_edge",
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


_SPECS: tuple[_Spec, ...] = (
    _Spec("32.1", "stage32_vector_operations_32_1", "Stage32VectorOperationsGenerator", "Vector Addition and Scalar Multiplication", "stage32_vector_operations", "linear_vector_operations", _b_vector_ops),
    _Spec("32.2", "stage32_dot_norm_32_2", "Stage32DotNormGenerator", "Dot Product and Norm Squared", "stage32_dot_norm", "linear_dot_norm", _b_dot_norm),
    _Spec("32.3", "stage32_matrix_affine_32_3", "Stage32MatrixAffineGenerator", "Matrix Addition and Scalar Multiplication", "stage32_matrix_affine", "linear_matrix_affine", _b_matrix_affine),
    _Spec("32.4", "stage32_matrix_multiplication_32_4", "Stage32MatrixMultiplicationGenerator", "Matrix Multiplication", "stage32_matrix_multiplication", "linear_matrix_multiplication", _b_matrix_multiply),
    _Spec("32.5", "stage32_linear_system_32_5", "Stage32LinearSystemGenerator", "Linear Systems", "stage32_linear_system", "linear_system_solution", _b_linear_system),
    _Spec("32.6", "stage32_row_reduction_32_6", "Stage32RowReductionGenerator", "Row Reduction Operations", "stage32_row_reduction", "linear_rref", _b_row_reduction),
    _Spec("32.7", "stage32_determinant_32_7", "Stage32DeterminantGenerator", "Determinants", "stage32_determinant", "linear_determinant", _b_determinant),
    _Spec("32.8", "stage32_inverse_32_8", "Stage32InverseGenerator", "Matrix Inverses", "stage32_inverse", "linear_inverse2", _b_inverse),
    _Spec("32.9", "stage32_rank_nullity_32_9", "Stage32RankNullityGenerator", "Rank and Nullity", "stage32_rank_nullity", "linear_rank_nullity", _b_rank_nullity),
    _Spec("32.10", "stage32_linear_image_32_10", "Stage32LinearImageGenerator", "Linear Transformation Images", "stage32_linear_image", "linear_image", _b_linear_image),
    _Spec("32.11", "stage32_span_membership_32_11", "Stage32SpanMembershipGenerator", "Span Membership", "stage32_span_membership", "linear_span_membership", _b_span_membership),
    _Spec("32.12", "stage32_linear_assembly_32_12", "Stage32LinearAssemblyGenerator", "Computational Linear Algebra Assembly", "stage32_linear_assembly", "linear_assembly", _b_stage32_assembly),
    _Spec("33.1", "stage33_linear_independence_33_1", "Stage33LinearIndependenceGenerator", "Linear Independence", "stage33_linear_independence", "linear_independence", _b_independence),
    _Spec("33.2", "stage33_basis_dimension_33_2", "Stage33BasisDimensionGenerator", "Basis and Dimension", "stage33_basis_dimension", "linear_basis_dimension", _b_basis_dimension),
    _Spec("33.3", "stage33_change_basis_33_3", "Stage33ChangeBasisGenerator", "Change of Basis", "stage33_change_basis", "linear_change_basis", _b_change_basis),
    _Spec("33.4", "stage33_eigenvalues_33_4", "Stage33EigenvaluesGenerator", "Eigenvalues", "stage33_eigenvalues", "linear_eigenvalues", _b_eigenvalues),
    _Spec("33.5", "stage33_eigenvector_33_5", "Stage33EigenvectorGenerator", "Eigenvectors and Eigenspaces", "stage33_eigenvector", "linear_eigenvector", _b_eigenvector),
    _Spec("33.6", "stage33_diagonalization_33_6", "Stage33DiagonalizationGenerator", "Diagonalization", "stage33_diagonalization", "linear_diagonalization", _b_diagonalization),
    _Spec("33.7", "stage33_projection_33_7", "Stage33ProjectionGenerator", "Orthogonality and Projections", "stage33_projection", "linear_projection", _b_projection),
    _Spec("33.8", "stage33_gram_schmidt_33_8", "Stage33GramSchmidtGenerator", "Gram-Schmidt Lite", "stage33_gram_schmidt", "linear_gram_schmidt", _b_gram_schmidt),
    _Spec("33.9", "stage33_least_squares_33_9", "Stage33LeastSquaresGenerator", "Least Squares", "stage33_least_squares", "linear_least_squares", _b_least_squares),
    _Spec("33.10", "stage33_quadratic_form_33_10", "Stage33QuadraticFormGenerator", "Quadratic Forms", "stage33_quadratic_form", "linear_quadratic_form", _b_quadratic_form),
    _Spec("33.11", "stage33_positive_definite_33_11", "Stage33PositiveDefiniteGenerator", "Positive Definiteness", "stage33_positive_definite", "linear_positive_definite", _b_positive_definite),
    _Spec("33.12", "stage33_concept_assembly_33_12", "Stage33ConceptAssemblyGenerator", "Conceptual Linear Algebra Assembly", "stage33_concept_assembly", "linear_concept_assembly", _b_stage33_assembly),
    _Spec("33.13", "stage33_symmetric_eigenvalues_33_13", "Stage33SymmetricEigenvaluesGenerator", "Symmetric Eigenvalues (Correlation Form)", "stage33_symmetric_eigenvalues", "linear_symmetric_eigenvalues", _b_symmetric_eigenvalues),
    _Spec("33.14", "stage33_rational_eigenvalues_33_14", "Stage33RationalEigenvaluesGenerator", "Rational Eigenvalues in [0,1]", "stage33_rational_eigenvalues", "linear_rational_eigenvalues", _b_rational_eigenvalues),
    _Spec("33.15", "stage33_normalized_eigenvector_33_15", "Stage33NormalizedEigenvectorGenerator", "Normalized Eigenvectors", "stage33_normalized_eigenvector", "linear_normalized_eigenvector", _b_normalized_eigenvector),
)


def _register(spec: _Spec) -> None:
    cls = type(spec.class_name, (_LinearAlgebraBase,), {"_spec": spec})
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
