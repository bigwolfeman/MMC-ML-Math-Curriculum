"""
Stage 6 Algebra generators — polynomial operations, FOIL, factoring,
polynomial division, quadratic equations, and systems of equations.

Phases:
  6.1.x — Polynomial Operations
  6.2.x — FOIL & Special Products
  6.3.x — Factoring
  6.4.x — Polynomial Division
  6.5.x — Quadratic Equations
  6.6.x — Systems of Equations

CRITICAL: Scratchpads contain PURE symbols — zero natural language.
"""

from __future__ import annotations

import math
import random
from math import gcd
from typing import List, Optional, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_EQUALS,
    SCRATCH_ARROW,
    SCRATCH_GCD,
)

__all__ = [
    # Phase 1
    "AlgCombineLinearGenerator",
    "AlgCombineQuadGenerator",
    "AlgPolyAddSubGenerator",
    "AlgMonoMultGenerator",
    "AlgPolyOpsLgGenerator",
    # Phase 2
    "AlgFoilBasicGenerator",
    "AlgFoilNegGenerator",
    "AlgFoilGeneralGenerator",
    "AlgFoilSpecialGenerator",
    "AlgFoilLgGenerator",
    # Phase 3
    "AlgFactorGcfGenerator",
    "AlgFactorTrinomialPosGenerator",
    "AlgFactorTrinomialMixGenerator",
    "AlgFactorLeadingGenerator",
    "AlgFactorSpecialGenerator",
    "AlgFactorCubesGenerator",
    # Phase 4
    "AlgPolyDivMonoGenerator",
    "AlgPolyDivLinearGenerator",
    "AlgPolyDivHigherGenerator",
    # Phase 5
    "AlgQuadFactorSimpleGenerator",
    "AlgQuadFactorLeadGenerator",
    "AlgQuadFormulaRationalGenerator",
    "AlgQuadFormulaIrrationalGenerator",
    "AlgQuadLgGenerator",
    # Phase 6
    "AlgSystemSubGenerator",
    "AlgSystemElimGenerator",
    "AlgSystemGeneralGenerator",
    "AlgSystemLgGenerator",
]

# =============================================================================
# Shared helpers
# =============================================================================

M = SCRATCH_MINUS
P = SCRATCH_PLUS
T = SCRATCH_TIMES
D = SCRATCH_DIV
EQ = SCRATCH_EQUALS
AR = SCRATCH_ARROW
GCD = SCRATCH_GCD


def _fmt(n: int) -> str:
    return f"{n:,}"


def _s(n: int) -> str:
    """Signed integer string using proper minus."""
    if n < 0:
        return f"{M}{_fmt(abs(n))}"
    return _fmt(n)


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _expand_question(rng: random.Random, expr: str) -> str:
    return _question(
        rng,
        (
            "Expand ${expr}$.",
            "Multiply out ${expr}$.",
            "Write ${expr}$ in standard polynomial form.",
            "Distribute and combine ${expr}$.",
        ),
        expr=expr,
    )


def _factor_question(rng: random.Random, expr: str) -> str:
    return _question(
        rng,
        (
            "Factor ${expr}$.",
            "Rewrite ${expr}$ as a product.",
            "Find the polynomial factorization of ${expr}$.",
            "Split ${expr}$ into factors.",
        ),
        expr=expr,
    )


def _system_question(rng: random.Random, eq1: str, eq2: str) -> str:
    return _question(
        rng,
        (
            "Solve the system ${eq1}$, ${eq2}$.",
            "Find $(x,y)$ satisfying ${eq1}$ and ${eq2}$.",
            "Use elimination on ${eq1}$ with ${eq2}$.",
            "Determine the solution pair for ${eq1}$, ${eq2}$.",
        ),
        eq1=eq1,
        eq2=eq2,
    )


def _system_question_elim(rng: random.Random, eq1: str, eq2: str, var: str) -> str:
    """System question that names the variable to eliminate first.

    The elimination direction changes the whole scratchpad derivation, so it must
    be stated in the question — otherwise the trace is not knowable from the
    equations alone. Every phrasing names ``var`` explicitly.
    """
    return _question(
        rng,
        (
            "Solve the system ${eq1}$, ${eq2}$ by eliminating ${var}$.",
            "Use elimination on ${eq1}$ with ${eq2}$, removing ${var}$ first.",
            "Eliminate ${var}$ to solve ${eq1}$, ${eq2}$.",
            "Solve ${eq1}$ and ${eq2}$, eliminating ${var}$ first.",
        ),
        eq1=eq1,
        eq2=eq2,
        var=var,
    )


def _step(content: str, op: str = "") -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=op)


def _coeff_str(c: int, var: str = "x", degree: int = 1) -> str:
    """Format c*var^degree term (no leading sign)."""
    vp = var if degree == 1 else f"{var}^{degree}"
    if c == 1:
        return vp
    elif c == -1:
        return f"{M}{vp}"
    elif c < 0:
        return f"{M}{_fmt(abs(c))}{vp}"
    else:
        return f"{_fmt(c)}{vp}"


def _term_str(c: int, var: str = "x", degree: int = 1) -> str:
    """Format c*var^degree with leading sign (for inline use)."""
    vp = var if degree == 1 else f"{var}^{degree}"
    if degree == 0:
        return _s(c)
    if c == 0:
        return ""
    if c == 1:
        return f"{P} {vp}"
    elif c == -1:
        return f"{M} {vp}"
    elif c > 0:
        return f"{P} {_fmt(c)}{vp}"
    else:
        return f"{M} {_fmt(abs(c))}{vp}"


def _poly_str(terms: list[tuple[int, int]], var: str = "x") -> str:
    """
    Format polynomial from list of (coeff, degree) tuples, descending degree.
    terms: [(coeff, degree), ...] sorted desc by degree.
    """
    parts = []
    for i, (c, deg) in enumerate(terms):
        if c == 0:
            continue
        if deg == 0:
            token = _fmt(abs(c))
        elif deg == 1:
            token = f"{var}" if abs(c) == 1 else f"{_fmt(abs(c))}{var}"
        else:
            token = f"{var}^{deg}" if abs(c) == 1 else f"{_fmt(abs(c))}{var}^{deg}"

        if i == 0:
            if c < 0:
                parts.append(f"{M}{token}")
            else:
                parts.append(token)
        else:
            if c < 0:
                parts.append(f"{M} {token}")
            else:
                parts.append(f"{P} {token}")
    return " ".join(parts) if parts else "0"


def _maybe_neg(rng: random.Random, val: int, prob: float = 0.3) -> int:
    if val != 0 and rng.random() < prob:
        return -val
    return val


# =============================================================================
# Phase 1: Polynomial Operations
# =============================================================================

@GeneratorRegistry.register("alg_combine_linear")
class AlgCombineLinearGenerator(ProblemGenerator):
    """6.1.1 — Combine like terms (linear)."""

    @property
    def stage(self) -> str:
        return "6.1.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["combine_linear"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        n_terms = rng.randint(2, 4)
        coeffs = [_maybe_neg(rng, rng.randint(1, 9), 0.3) for _ in range(n_terms)]
        const = _maybe_neg(rng, rng.randint(0, 9), 0.3)

        # Build expression string
        parts = []
        for i, c in enumerate(coeffs):
            if i == 0:
                parts.append(_coeff_str(c))
            else:
                if c < 0:
                    parts.append(f"{M} {_fmt(abs(c))}x")
                else:
                    parts.append(f"{P} {_fmt(c)}x")
        if const != 0:
            if const < 0:
                parts.append(f"{M} {_fmt(abs(const))}")
            else:
                parts.append(f"{P} {_fmt(const)}")

        expr = " ".join(parts)
        total_x = sum(coeffs)
        # answer polynomial
        ans_terms = []
        if total_x != 0:
            ans_terms.append(_coeff_str(total_x))
        if const != 0:
            if ans_terms:
                if const > 0:
                    ans_terms.append(f"{P} {_fmt(const)}")
                else:
                    ans_terms.append(f"{M} {_fmt(abs(const))}")
            else:
                ans_terms.append(_s(const))
        answer = " ".join(ans_terms) if ans_terms else "0"

        # Build steps
        sum_expr = " ".join(
            ([_s(coeffs[0])] + [f"{P} {_s(c)}" if c >= 0 else f"{M} {_fmt(abs(c))}" for c in coeffs[1:]])
        )
        # simpler: just show the arithmetic
        coeff_parts = []
        for i, c in enumerate(coeffs):
            if i == 0:
                coeff_parts.append(_s(c))
            else:
                if c < 0:
                    coeff_parts.append(f"{M} {_fmt(abs(c))}")
                else:
                    coeff_parts.append(f"{P} {_fmt(c)}")
        coeff_arith = " ".join(coeff_parts)

        steps = [
            _step(expr, "restate"),
            _step(f"x: {coeff_arith} {EQ} {_s(total_x)}", "collect"),
            _step(answer, "result"),
        ]

        return Problem(
            question_template=f"{{{{SIMPLIFY_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_combine_quad")
class AlgCombineQuadGenerator(ProblemGenerator):
    """6.1.2 — Combine like terms (quadratic+)."""

    @property
    def stage(self) -> str:
        return "6.1.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["combine_quad"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # 2-4 terms with mixed x^2, x, const
        a1 = _maybe_neg(rng, rng.randint(1, 9), 0.3)
        a2 = _maybe_neg(rng, rng.randint(1, 9), 0.3)
        b1 = _maybe_neg(rng, rng.randint(0, 9), 0.3)
        b2 = _maybe_neg(rng, rng.randint(0, 9), 0.3)
        const = _maybe_neg(rng, rng.randint(0, 9), 0.3)

        # Build: a1 x^2 + b1 x + a2 x^2 + b2 x + const
        def fmt_x2(c, first=False):
            if c == 0:
                return ""
            if first:
                return _coeff_str(c, "x", 2)
            return f"{P} {_fmt(c)}x^2" if c > 0 else f"{M} {_fmt(abs(c))}x^2"

        def fmt_x(c):
            if c == 0:
                return ""
            return f"{P} {_fmt(c)}x" if c > 0 else f"{M} {_fmt(abs(c))}x"

        def fmt_c(c):
            if c == 0:
                return ""
            return f"{P} {_fmt(c)}" if c > 0 else f"{M} {_fmt(abs(c))}"

        parts = []
        parts.append(_coeff_str(a1, "x", 2))
        if b1 != 0:
            parts.append(fmt_x(b1))
        if a2 != 0:
            parts.append(fmt_x2(a2))
        if b2 != 0:
            parts.append(fmt_x(b2))
        if const != 0:
            parts.append(fmt_c(const))

        expr = " ".join(p for p in parts if p)

        total_x2 = a1 + a2
        total_x = b1 + b2

        # Collect x^2
        x2_arith_parts = [_s(a1)]
        if a2 < 0:
            x2_arith_parts.append(f"{M} {_fmt(abs(a2))}")
        else:
            x2_arith_parts.append(f"{P} {_fmt(a2)}")
        x2_arith = " ".join(x2_arith_parts)

        # Collect x
        x_arith_parts = [_s(b1)]
        if b2 < 0:
            x_arith_parts.append(f"{M} {_fmt(abs(b2))}")
        else:
            x_arith_parts.append(f"{P} {_fmt(b2)}")
        x_arith = " ".join(x_arith_parts)

        # Build answer
        ans_parts = []
        if total_x2 != 0:
            ans_parts.append(_coeff_str(total_x2, "x", 2))
        if total_x != 0:
            if ans_parts:
                ans_parts.append(fmt_x(total_x))
            else:
                ans_parts.append(_coeff_str(total_x, "x", 1))
        if const != 0:
            if ans_parts:
                ans_parts.append(fmt_c(const))
            else:
                ans_parts.append(_s(const))
        answer = " ".join(ans_parts) if ans_parts else "0"

        steps = [
            _step(expr, "restate"),
            _step(f"x^2: {x2_arith} {EQ} {_s(total_x2)}", "collect_x2"),
            _step(f"x: {x_arith} {EQ} {_s(total_x)}", "collect_x"),
            _step(answer, "result"),
        ]

        return Problem(
            question_template=f"{{{{SIMPLIFY_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_poly_addsub")
class AlgPolyAddSubGenerator(ProblemGenerator):
    """6.1.3 — Polynomial add/sub."""

    @property
    def stage(self) -> str:
        return "6.1.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["poly_addsub"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        op = rng.choice(["+", "-"])
        degree = rng.randint(2, 3)

        def rand_poly(deg):
            coeffs = []
            for d in range(deg, -1, -1):
                c = _maybe_neg(rng, rng.randint(1, 9), 0.35)
                coeffs.append((c, d))
            return coeffs

        p1 = rand_poly(degree)
        p2 = rand_poly(degree)

        def poly_to_str(terms, parens=True):
            parts = []
            for i, (c, d) in enumerate(terms):
                if i == 0:
                    if d == 0:
                        parts.append(_s(c))
                    elif d == 1:
                        parts.append(_coeff_str(c, "x", 1))
                    else:
                        parts.append(_coeff_str(c, "x", d))
                else:
                    if d == 0:
                        parts.append(f"{P} {_fmt(c)}" if c > 0 else f"{M} {_fmt(abs(c))}")
                    elif d == 1:
                        parts.append(f"{P} {_fmt(c)}x" if c > 0 else f"{M} {_fmt(abs(c))}x")
                    else:
                        parts.append(f"{P} {_fmt(c)}x^{d}" if c > 0 else f"{M} {_fmt(abs(c))}x^{d}")
            s = " ".join(parts)
            return f"({s})" if parens else s

        p1_str = poly_to_str(p1)
        p2_str = poly_to_str(p2)

        if op == "+":
            result_coeffs = [(c1 + c2, d) for (c1, d), (c2, _) in zip(p1, p2)]
            expr = f"{p1_str} {P} {p2_str}"
            op_sym = P
        else:
            result_coeffs = [(c1 - c2, d) for (c1, d), (c2, _) in zip(p1, p2)]
            expr = f"{p1_str} {M} {p2_str}"

        # Steps
        steps = [_step(expr, "restate")]

        if op == "-":
            # Show distribution of minus
            dist_parts = []
            for i, (c, d) in enumerate(p2):
                neg_c = -c
                if i == 0:
                    if d == 0:
                        dist_parts.append(_s(neg_c))
                    elif d == 1:
                        dist_parts.append(_coeff_str(neg_c, "x", 1))
                    else:
                        dist_parts.append(_coeff_str(neg_c, "x", d))
                else:
                    if neg_c > 0:
                        dist_parts.append(f"{P} {_fmt(neg_c)}{'x' if d == 1 else ('x^' + str(d)) if d > 1 else ''}")
                    else:
                        vc = f"{'x' if d == 1 else ('x^' + str(d)) if d > 1 else ''}"
                        dist_parts.append(f"{M} {_fmt(abs(neg_c))}{vc}")
            p1_inner = poly_to_str(p1, parens=False)
            steps.append(_step(f"{p1_inner} {P} {' '.join(dist_parts)}", "distribute"))

        # Collect by degree
        for d in sorted(set(deg for _, deg in p1), reverse=True):
            c1 = next(c for c, deg in p1 if deg == d)
            c2 = next(c for c, deg in p2 if deg == d)
            if op == "+":
                arith = f"{_s(c1)} {P} {_fmt(c2)}" if c2 >= 0 else f"{_s(c1)} {M} {_fmt(abs(c2))}"
                res = c1 + c2
            else:
                arith = f"{_s(c1)} {M} {_fmt(abs(c2))}" if c2 >= 0 else f"{_s(c1)} {P} {_fmt(abs(c2))}"
                res = c1 - c2
            deg_label = "x^" + str(d) if d > 1 else ("x" if d == 1 else "c")
            steps.append(_step(f"{deg_label}: {arith} {EQ} {_s(res)}", f"collect_d{d}"))

        # Result
        result_str = poly_to_str(result_coeffs, parens=False)
        answer = result_str
        steps.append(_step(answer, "result"))

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_mono_mult")
class AlgMonoMultGenerator(ProblemGenerator):
    """6.1.4 — Monomial × polynomial."""

    @property
    def stage(self) -> str:
        return "6.1.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["mono_mult"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # Monomial: a * x^m, pick a in [2,9], m in [0,2]
        mono_coeff = _maybe_neg(rng, rng.randint(2, 9), 0.3)
        mono_deg = rng.randint(0, 2)
        # Polynomial: degree 2-3, 2-3 terms
        poly_deg = rng.randint(2, 3)
        poly = []
        for d in range(poly_deg, -1, -1):
            c = _maybe_neg(rng, rng.randint(1, 9), 0.35)
            poly.append((c, d))

        def mono_str(c, d):
            if d == 0:
                return _s(c) if c < 0 else _fmt(c)
            elif d == 1:
                return _coeff_str(c, "x", 1)
            else:
                return _coeff_str(c, "x", d)

        def poly_fmt(terms):
            parts = []
            for i, (c, d) in enumerate(terms):
                if i == 0:
                    parts.append(mono_str(c, d))
                else:
                    if c > 0:
                        parts.append(f"{P} {_fmt(c)}{'x^' + str(d) if d > 1 else 'x' if d == 1 else ''}")
                    else:
                        parts.append(f"{M} {_fmt(abs(c))}{'x^' + str(d) if d > 1 else 'x' if d == 1 else ''}")
            return " ".join(parts)

        poly_str_inner = poly_fmt(poly)
        mono_display = mono_str(mono_coeff, mono_deg)
        expr = f"{mono_display}({poly_str_inner})"

        # Compute result terms
        result = []
        steps = [_step(expr, "restate")]
        for c, d in poly:
            rc = mono_coeff * c
            rd = mono_deg + d
            result.append((rc, rd))
            # Step: mono × term
            term_display = mono_str(c, d) if c >= 0 else f"({mono_str(c, d)})"
            if mono_deg == 0:
                lhs_step = f"{mono_display} {T} {term_display}"
            else:
                lhs_step = f"{mono_display} {T} {term_display}"
            rhs_step = mono_str(rc, rd)
            steps.append(_step(f"{lhs_step} {EQ} {rhs_step}", "distribute"))

        answer = poly_fmt(result)
        steps.append(_step(answer, "result"))

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_poly_ops_lg")
class AlgPolyOpsLgGenerator(ProblemGenerator):
    """6.1.5 — Poly ops with 2-3 digit coefficients."""

    @property
    def stage(self) -> str:
        return "6.1.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["poly_ops_lg"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        op_type = rng.choice(["combine", "addsub", "mono_mult"])

        if op_type == "combine":
            # Large coefficient combine like terms
            coeffs = [_maybe_neg(rng, rng.randint(10, 99), 0.3) for _ in range(3)]
            const = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            parts = [_coeff_str(coeffs[0])]
            for c in coeffs[1:]:
                parts.append(f"{P} {_fmt(c)}x" if c > 0 else f"{M} {_fmt(abs(c))}x")
            if const > 0:
                parts.append(f"{P} {_fmt(const)}")
            else:
                parts.append(f"{M} {_fmt(abs(const))}")
            expr = " ".join(parts)
            total = sum(coeffs)
            ans_parts = []
            if total != 0:
                ans_parts.append(_coeff_str(total))
            if const != 0:
                if ans_parts:
                    ans_parts.append(f"{P} {_fmt(const)}" if const > 0 else f"{M} {_fmt(abs(const))}")
                else:
                    ans_parts.append(_s(const))
            answer = " ".join(ans_parts) if ans_parts else "0"
            coeff_parts = [_s(coeffs[0])]
            for c in coeffs[1:]:
                coeff_parts.append(f"{P} {_fmt(c)}" if c >= 0 else f"{M} {_fmt(abs(c))}")
            steps = [
                _step(expr, "restate"),
                _step(f"x: {' '.join(coeff_parts)} {EQ} {_s(total)}", "collect"),
                _step(answer, "result"),
            ]
            query = "SIMPLIFY_QUERY"
            spin = {"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"}
        elif op_type == "addsub":
            op = rng.choice(["+", "-"])
            a1 = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            b1 = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            c1 = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            a2 = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            b2 = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            c2 = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            p1s = f"({_coeff_str(a1, 'x', 2)} {P if b1 >= 0 else M} {_fmt(abs(b1))}x {P if c1 >= 0 else M} {_fmt(abs(c1))})"
            p2s = f"({_coeff_str(a2, 'x', 2)} {P if b2 >= 0 else M} {_fmt(abs(b2))}x {P if c2 >= 0 else M} {_fmt(abs(c2))})"
            if op == "+":
                expr = f"{p1s} {P} {p2s}"
                ra, rb, rc = a1 + a2, b1 + b2, c1 + c2
            else:
                expr = f"{p1s} {M} {p2s}"
                ra, rb, rc = a1 - a2, b1 - b2, c1 - c2
            ans_parts = [_coeff_str(ra, "x", 2)]
            if rb != 0:
                ans_parts.append(f"{P} {_fmt(rb)}x" if rb > 0 else f"{M} {_fmt(abs(rb))}x")
            if rc != 0:
                ans_parts.append(f"{P} {_fmt(rc)}" if rc > 0 else f"{M} {_fmt(abs(rc))}")
            answer = " ".join(ans_parts)
            sign = "+" if op == "+" else "-"
            steps = [
                _step(expr, "restate"),
                _step(f"x^2: {_s(a1)} {P if a2 >= 0 else M} {_fmt(abs(a2))} {EQ} {_s(ra)}", "collect_x2"),
                _step(f"x: {_s(b1)} {P if b2 >= 0 else M} {_fmt(abs(b2))} {EQ} {_s(rb)}", "collect_x"),
                _step(f"c: {_s(c1)} {P if c2 >= 0 else M} {_fmt(abs(c2))} {EQ} {_s(rc)}", "collect_c"),
                _step(answer, "result"),
            ]
            query = "COMPUTE_QUERY"
            spin = {"COMPUTE_QUERY": "COMPUTE_QUERY"}
        else:  # mono_mult
            mono = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            a = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            b = _maybe_neg(rng, rng.randint(10, 99), 0.3)
            poly_s = f"{_coeff_str(a, 'x', 2)} {P if b >= 0 else M} {_fmt(abs(b))}x"
            expr = f"{_s(mono)}x({poly_s})"
            ra = mono * a
            rb = mono * b
            ans = f"{_coeff_str(ra, 'x', 3)} {P if rb >= 0 else M} {_fmt(abs(rb))}x^2"
            steps = [
                _step(expr, "restate"),
                _step(f"{_s(mono)}x {T} {_coeff_str(a, 'x', 2)} {EQ} {_coeff_str(ra, 'x', 3)}", "term1"),
                _step(f"{_s(mono)}x {T} {_coeff_str(b, 'x', 1)} {EQ} {_coeff_str(rb, 'x', 2)}", "term2"),
                _step(ans, "result"),
            ]
            answer = ans
            query = "COMPUTE_QUERY"
            spin = {"COMPUTE_QUERY": "COMPUTE_QUERY"}

        return Problem(
            question_template=f"{{{{{query}}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots=spin,
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 2: FOIL & Special Products
# =============================================================================

def _foil_steps(a: int, b: int, c: int, d: int) -> Tuple[ReasoningStep, ...]:
    """
    Steps for (ax + b)(cx + d) FOIL expansion.
    Returns steps list.
    """
    # F: ax * cx = ac x^2
    # O: ax * d = ad x
    # I: b * cx = bc x
    # L: b * d = bd
    ac = a * c
    ad = a * d
    bc = b * c
    bd = b * d
    mid = ad + bc
    # format factors
    def fmt_factor(coeff, const):
        if coeff == 1:
            xp = "x"
        elif coeff == -1:
            xp = f"{M}x"
        else:
            xp = f"{_fmt(coeff)}x" if coeff > 0 else f"{M}{_fmt(abs(coeff))}x"
        if const == 0:
            return xp
        elif const > 0:
            return f"{xp} {P} {_fmt(const)}"
        else:
            return f"{xp} {M} {_fmt(abs(const))}"

    f1 = fmt_factor(a, b)
    f2 = fmt_factor(c, d)
    expr = f"({f1})({f2})"

    # F term
    f_lhs = f"{_coeff_str(a, 'x', 1)} {T} {_coeff_str(c, 'x', 1)}"
    f_rhs = _coeff_str(ac, "x", 2)

    # O term
    d_abs = abs(d)
    d_display = f"({M}{_fmt(d_abs)})" if d < 0 else _fmt(d)
    o_lhs = f"{_coeff_str(a, 'x', 1)} {T} {d_display}"
    o_rhs = _coeff_str(ad, "x", 1) if ad != 0 else "0"

    # I term
    b_abs = abs(b)
    b_display = f"({M}{_fmt(b_abs)})" if b < 0 else _fmt(b)
    i_lhs = f"{b_display} {T} {_coeff_str(c, 'x', 1)}"
    i_rhs = _coeff_str(bc, "x", 1) if bc != 0 else "0"

    # L term
    l_lhs = f"{b_display} {T} {d_display}"
    l_rhs = _s(bd)

    # Before-combine line
    parts_before = [_coeff_str(ac, "x", 2)]
    if ad != 0:
        parts_before.append(f"{P} {_fmt(ad)}x" if ad > 0 else f"{M} {_fmt(abs(ad))}x")
    if bc != 0:
        parts_before.append(f"{P} {_fmt(bc)}x" if bc > 0 else f"{M} {_fmt(abs(bc))}x")
    if bd != 0:
        parts_before.append(f"{P} {_fmt(bd)}" if bd > 0 else f"{M} {_fmt(abs(bd))}")
    before_combine = " ".join(parts_before)

    # Final answer
    ans_parts = [_coeff_str(ac, "x", 2)]
    if mid != 0:
        ans_parts.append(f"{P} {_fmt(mid)}x" if mid > 0 else f"{M} {_fmt(abs(mid))}x")
    if bd != 0:
        ans_parts.append(f"{P} {_fmt(bd)}" if bd > 0 else f"{M} {_fmt(abs(bd))}")
    answer = " ".join(ans_parts)

    steps = [
        _step(expr, "restate"),
        _step(f"{f_lhs} {EQ} {f_rhs}", "F"),
        _step(f"{o_lhs} {EQ} {o_rhs}", "O"),
        _step(f"{i_lhs} {EQ} {i_rhs}", "I"),
        _step(f"{l_lhs} {EQ} {l_rhs}", "L"),
        _step(before_combine, "expand"),
        _step(answer, "combine"),
    ]
    return tuple(steps), answer, expr


@GeneratorRegistry.register("alg_foil_basic")
class AlgFoilBasicGenerator(ProblemGenerator):
    """6.2.1 — Basic FOIL (x+a)(x+b), a,b in [1,9]."""

    @property
    def stage(self) -> str:
        return "6.2.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["foil_basic"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        a = rng.randint(1, 9)
        b = rng.randint(1, 9)
        steps, answer, expr = _foil_steps(1, a, 1, b)
        return Problem(
            question_template=_expand_question(rng, expr),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_foil_neg")
class AlgFoilNegGenerator(ProblemGenerator):
    """6.2.2 — FOIL with negatives."""

    @property
    def stage(self) -> str:
        return "6.2.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["foil_neg"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        a = rng.randint(1, 9)
        b = rng.randint(1, 9)
        # At least one negative
        signs = rng.choice([(-1, 1), (1, -1), (-1, -1)])
        a = signs[0] * a
        b = signs[1] * b
        steps, answer, expr = _foil_steps(1, a, 1, b)
        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_foil_general")
class AlgFoilGeneralGenerator(ProblemGenerator):
    """6.2.3 — General FOIL (ax+b)(cx+d), a,c in [2,5], b,d in [-9,9]."""

    @property
    def stage(self) -> str:
        return "6.2.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["foil_general"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        a = rng.randint(2, 5)
        c = rng.randint(2, 5)
        # b == 0 or d == 0 zeroes out one of the O/I middle terms, leaving the
        # "expand" line with no like terms to combine — so the "combine" line
        # restates it byte-for-byte. Force both constants nonzero so there are
        # always two middle terms (ad·x and bc·x) for combine to merge.
        b = rng.choice([v for v in range(-9, 10) if v != 0])
        d = rng.choice([v for v in range(-9, 10) if v != 0])
        steps, answer, expr = _foil_steps(a, b, c, d)
        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_foil_special")
class AlgFoilSpecialGenerator(ProblemGenerator):
    """6.2.4 — Special products: (x+a)^2, (x-a)^2, (x+a)(x-a)."""

    @property
    def stage(self) -> str:
        return "6.2.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["foil_special"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        # CANNED-INSTANCE REPAIR 2026-08-01: `a` was drawn from 2..9 with a
        # leading coefficient pinned at 1, so the whole stage was 8 x 3 = 24
        # instances and every seed replayed one of them. The three kinds are the
        # SHAPE (disclosed by the printed product); the coefficients are values.
        rng = _rng if _rng is not None else random.Random()
        a = rng.randint(2, 40)
        m = rng.randint(1, 12)
        lead = "x" if m == 1 else f"{_fmt(m)}x"
        kind = rng.choice(["sq_pos", "sq_neg", "diff_sq"])

        if kind == "sq_pos":
            steps, answer, _ = _foil_steps(m, a, m, a)
            display = f"({lead} {P} {_fmt(a)})^2"
        elif kind == "sq_neg":
            steps, answer, _ = _foil_steps(m, -a, m, -a)
            display = f"({lead} {M} {_fmt(a)})^2"
        else:
            # (mx+a)(mx-a) = m^2x^2 - a^2
            steps, answer, _ = _foil_steps(m, a, m, -a)
            display = f"({lead} {P} {_fmt(a)})({lead} {M} {_fmt(a)})"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${display}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_foil_lg")
class AlgFoilLgGenerator(ProblemGenerator):
    """6.2.5 — FOIL with 2-digit coefficients."""

    @property
    def stage(self) -> str:
        return "6.2.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["foil_lg"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        a = _maybe_neg(rng, rng.randint(10, 99), 0.35)
        b = _maybe_neg(rng, rng.randint(10, 99), 0.35)
        c = _maybe_neg(rng, rng.randint(2, 9), 0.3)
        d = _maybe_neg(rng, rng.randint(2, 9), 0.3)
        steps, answer, expr = _foil_steps(c, a, d, b)
        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 3: Factoring
# =============================================================================

@GeneratorRegistry.register("alg_factor_gcf")
class AlgFactorGcfGenerator(ProblemGenerator):
    """6.3.1 — GCF factoring."""

    @property
    def stage(self) -> str:
        return "6.3.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["factor_gcf"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # Pick GCF (numeric part) and quotient polynomial
        gcf_n = rng.randint(2, 9)
        gcf_xdeg = rng.randint(0, 2)
        # Quotient: 2-3 terms, coefficients 1-9 (coprime to gcf_n within each)
        n_terms = rng.randint(2, 3)
        # The quotient must be PRIMITIVE (its coefficients share no common factor > 1);
        # otherwise gcf_n is not the TRUE GCF and the factorization is non-unique — e.g.
        # 3x^2(5x+5) and 5x^2(3x+3) both factor 15x^3+15x^2, and the `gcd(...)` trace step
        # would be wrong. Resample the whole coefficient set until it is primitive.
        while True:
            quot_terms = []
            for i in range(n_terms):
                c = rng.randint(1, 9)
                # ensure gcd(c, gcf_n) = 1 for clean factoring
                while math.gcd(c, gcf_n) != 1:
                    c = rng.randint(1, 9)
                d = n_terms - 1 - i  # degrees descending from n_terms-1
                quot_terms.append((c, d))
            if math.gcd(*[c for c, _ in quot_terms]) == 1:
                break

        # Build dividend: multiply each term by gcf
        dividend = [(gcf_n * c, d + gcf_xdeg) for c, d in quot_terms]

        def poly_fmt(terms):
            parts = []
            for i, (c, d) in enumerate(terms):
                if i == 0:
                    if d == 0:
                        parts.append(_fmt(c))
                    elif d == 1:
                        parts.append(_coeff_str(c, "x", 1))
                    else:
                        parts.append(_coeff_str(c, "x", d))
                else:
                    vd = "x^" + str(d) if d > 1 else "x" if d == 1 else ""
                    parts.append(f"{P} {_fmt(c)}{vd}")
            return " ".join(parts)

        dividend_str = poly_fmt(dividend)
        # GCF display
        if gcf_xdeg == 0:
            gcf_str = _fmt(gcf_n)
        elif gcf_xdeg == 1:
            gcf_str = f"{_fmt(gcf_n)}x"
        else:
            gcf_str = f"{_fmt(gcf_n)}x^{gcf_xdeg}"

        quot_str = poly_fmt(quot_terms)
        answer = f"{gcf_str}({quot_str})"

        # gcd(dividend coeffs) == gcf_n now holds by construction (quotient is primitive),
        # so the `gcd(...)` trace step below is exact.
        steps = [
            _step(dividend_str, "restate"),
            _step(f"{GCD}({', '.join(_fmt(c) for c, _ in dividend)}) {EQ} {_fmt(gcf_n)}", "gcd"),
            _step(answer, "result"),
        ]

        return Problem(
            question_template=f"{{{{FACTOR_QUERY}}}} ${dividend_str}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FACTOR_QUERY": "FACTOR_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_factor_trinomial_pos")
class AlgFactorTrinomialPosGenerator(ProblemGenerator):
    """6.3.2 — Trinomial positive factors x^2 + bx + c."""

    @property
    def stage(self) -> str:
        return "6.3.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["factor_trinomial_pos"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        p = rng.randint(1, 9)
        q = rng.randint(1, 9)
        # Canonical order: smaller root first. b and c are symmetric in p,q, so the
        # trinomial is identical either way — but the FACTORED answer/trace order must
        # be deterministic or it becomes an unlearnable coin-flip (guessable trace).
        p, q = sorted((p, q))
        b = p + q
        c = p * q
        # trinomial: x^2 + bx + c
        expr = f"x^2 {P} {_fmt(b)}x {P} {_fmt(c)}"
        answer = f"(x {P} {_fmt(p)})(x {P} {_fmt(q)})"
        steps = [
            _step(expr, "restate"),
            _step(f"p {T} q {EQ} {_fmt(c)}", "product"),
            _step(f"p {P} q {EQ} {_fmt(b)}", "sum"),
            _step(f"p {EQ} {_fmt(p)}, q {EQ} {_fmt(q)}", "find"),
            _step(answer, "result"),
        ]
        return Problem(
            question_template=_factor_question(rng, expr),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FACTOR_QUERY": "FACTOR_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_factor_trinomial_mix")
class AlgFactorTrinomialMixGenerator(ProblemGenerator):
    """6.3.3 — Trinomial mixed signs."""

    @property
    def stage(self) -> str:
        return "6.3.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["factor_trinomial_mix"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # At least one negative root
        p = rng.randint(1, 9)
        q = rng.randint(1, 9)
        sign_combo = rng.choice([(-1, 1), (1, -1), (-1, -1)])
        p = sign_combo[0] * p
        q = sign_combo[1] * q
        # Canonical order (ascending by value) — see 6.3.2. Keeps the factored answer
        # deterministic despite b,c being symmetric in p,q.
        p, q = sorted((p, q))
        b = p + q
        c = p * q

        def signed_term(val, var=""):
            if val == 0:
                return ""
            if var:
                if val == 1:
                    return f"{P} {var}"
                elif val == -1:
                    return f"{M} {var}"
                elif val > 0:
                    return f"{P} {_fmt(val)}{var}"
                else:
                    return f"{M} {_fmt(abs(val))}{var}"
            else:
                return f"{P} {_fmt(val)}" if val > 0 else f"{M} {_fmt(abs(val))}"

        b_part = signed_term(b, "x")
        c_part = signed_term(c)
        if b == 0:
            expr = f"x^2 {c_part}"
        else:
            expr = f"x^2 {b_part} {c_part}"

        def factor_str(r):
            if r > 0:
                return f"(x {P} {_fmt(r)})"
            elif r < 0:
                return f"(x {M} {_fmt(abs(r))})"
            else:
                return "(x)"

        answer = f"{factor_str(p)}{factor_str(q)}"

        steps = [
            _step(expr, "restate"),
            _step(f"p {T} q {EQ} {_s(c)}", "product"),
            _step(f"p {P} q {EQ} {_s(b)}", "sum"),
            _step(f"p {EQ} {_s(p)}, q {EQ} {_s(q)}", "find"),
            _step(answer, "result"),
        ]
        return Problem(
            question_template=_factor_question(rng, expr),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FACTOR_QUERY": "FACTOR_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_factor_leading")
class AlgFactorLeadingGenerator(ProblemGenerator):
    """6.3.4 — Leading coefficient (ax^2 + bx + c), factoring by grouping."""

    @property
    def stage(self) -> str:
        return "6.3.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["factor_leading"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # Pick factors (px+q)(rx+s)
        # Each binomial must be PRIMITIVE (gcd(coeff, const) == 1). Otherwise the
        # binomial carries extractable integer content (e.g. 2x+8 = 2(x+4)) that can
        # attach to either factor, giving genuinely DIFFERENT factorizations of the
        # same trinomial — not reorderings, so sorting can't canonicalize them. Forcing
        # primitivity makes every emitted trinomial content-free and its factorization
        # unique up to order (Gauss's lemma). GCF-extraction is a separate sub-skill.
        def _primitive_binomial():
            while True:
                lead = rng.randint(1, 5)
                const = _maybe_neg(rng, rng.randint(1, 9), 0.4)
                if math.gcd(lead, abs(const)) == 1:
                    return lead, const

        p, q = _primitive_binomial()
        r, s = _primitive_binomial()
        # Canonical order of the two binomial factors (ascending by (coeff, const)).
        # The expansion A,B,C is symmetric under swapping factors, so ordering the
        # ANSWER deterministically removes an unlearnable coin-flip (see 6.3.2).
        (p, q), (r, s) = sorted(((p, q), (r, s)))
        # Expand: pr x^2 + (ps + qr)x + qs
        A = p * r
        B = p * s + q * r
        C = q * s

        def tri_str(a, b, c):
            parts = [_coeff_str(a, "x", 2)]
            if b > 0:
                parts.append(f"{P} {_fmt(b)}x")
            elif b < 0:
                parts.append(f"{M} {_fmt(abs(b))}x")
            if c > 0:
                parts.append(f"{P} {_fmt(c)}")
            elif c < 0:
                parts.append(f"{M} {_fmt(abs(c))}")
            return " ".join(parts)

        expr = tri_str(A, B, C)

        # factor by grouping: find pair sum=B product=A*C
        prod_ac = A * C
        # find the split
        mn = None
        for i in range(1, abs(prod_ac) + 1):
            if prod_ac % i == 0:
                j = prod_ac // i
                if i + j == B:
                    mn = (i, j)
                    break
                if (-i) + (-j) == B:
                    mn = (-i, -j)
                    break
                if i + (-j) == B:
                    mn = (i, -j)
                    break
                if (-i) + j == B:
                    mn = (-i, j)
                    break

        def factor_fmt(c, xdeg):
            if xdeg == 0:
                return f"({_s(c)})"
            if c == 1:
                return f"(x {P} {_s(0)})" if False else f"x"
            return _coeff_str(c, "x", xdeg)

        def lin_factor(a, b):
            if b > 0:
                return f"({_coeff_str(a, 'x', 1)} {P} {_fmt(b)})"
            elif b < 0:
                return f"({_coeff_str(a, 'x', 1)} {M} {_fmt(abs(b))})"
            else:
                return f"({_coeff_str(a, 'x', 1)})"

        f1 = lin_factor(p, q)
        f2 = lin_factor(r, s)
        answer = f"{f1}{f2}"

        steps = [_step(expr, "restate")]
        if mn:
            m, n = mn
            steps.append(_step(f"a {T} c {EQ} {_fmt(A)} {T} {_s(C)} {EQ} {_s(prod_ac)}", "product"))
            m_s = _s(m)
            n_s = _s(n)
            steps.append(_step(f"p {T} q {EQ} {_s(prod_ac)}, p {P} q {EQ} {_s(B)}", "find_pair"))
            steps.append(_step(f"p {EQ} {m_s}, q {EQ} {n_s}", "split"))
            # rewrite with split
            rewritten = tri_str(A, 0, 0).rstrip() + f" {P if m >= 0 else M} {_fmt(abs(m))}x {P if n >= 0 else M} {_fmt(abs(n))}x {P if C >= 0 else M} {_fmt(abs(C))}"
            steps.append(_step(rewritten, "rewrite"))
        steps.append(_step(answer, "result"))

        return Problem(
            question_template=_factor_question(rng, expr),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FACTOR_QUERY": "FACTOR_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_factor_special")
class AlgFactorSpecialGenerator(ProblemGenerator):
    """6.3.5 — Difference of squares & perfect square trinomials."""

    @property
    def stage(self) -> str:
        return "6.3.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["factor_special"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        # CANNED-INSTANCE REPAIR 2026-08-01: `a` was 2..9 with the leading
        # coefficient pinned at 1 -- 24 instances behind 4 question phrasings.
        # `m` (the leading root) is now drawn too, subject to gcd(m, a) = 1: a
        # shared factor would make `m^2x^2 - a^2` factor as `g^2(...)` as well,
        # i.e. two right answers for one question.
        rng = _rng if _rng is not None else random.Random()
        for _ in range(64):
            a = rng.randint(2, 30)
            m = rng.randint(1, 12)
            if gcd(m, a) == 1:
                break
        else:  # pragma: no cover - coprime pairs are dense
            a, m = 2, 1
        kind = rng.choice(["diff_sq", "perf_sq_pos", "perf_sq_neg"])
        lead = "x" if m == 1 else f"{_fmt(m)}x"
        lead_sq = "x^2" if m == 1 else f"{_fmt(m * m)}x^2"
        two_ma = 2 * m * a
        a2 = a * a

        if kind == "diff_sq":
            expr = f"{lead_sq} {M} {_fmt(a2)}"
            answer = f"({lead} {P} {_fmt(a)})({lead} {M} {_fmt(a)})"
            steps = [
                _step(expr, "restate"),
                _step(f"({lead})^2 {M} {_fmt(a)}^2", "identify"),
                _step(answer, "factor"),
            ]
        elif kind == "perf_sq_pos":
            # m^2x^2 + 2max + a^2 = (mx+a)^2
            expr = f"{lead_sq} {P} {_fmt(two_ma)}x {P} {_fmt(a2)}"
            answer = f"({lead} {P} {_fmt(a)})^2"
            steps = [
                _step(expr, "restate"),
                _step(f"{lead_sq} {EQ} ({lead})^2, {_fmt(a2)} {EQ} {_fmt(a)}^2", "identify_const"),
                _step(f"2 {T} {_fmt(m)} {T} {_fmt(a)} {EQ} {_fmt(two_ma)}", "identify_mid"),
                _step(answer, "factor"),
            ]
        else:
            # m^2x^2 - 2max + a^2 = (mx-a)^2
            expr = f"{lead_sq} {M} {_fmt(two_ma)}x {P} {_fmt(a2)}"
            answer = f"({lead} {M} {_fmt(a)})^2"
            steps = [
                _step(expr, "restate"),
                _step(f"{lead_sq} {EQ} ({lead})^2, {_fmt(a2)} {EQ} {_fmt(a)}^2", "identify_const"),
                _step(f"2 {T} {_fmt(m)} {T} {_fmt(a)} {EQ} {_fmt(two_ma)}", "identify_mid"),
                _step(answer, "factor"),
            ]

        return Problem(
            question_template=_factor_question(rng, expr),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FACTOR_QUERY": "FACTOR_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_factor_cubes")
class AlgFactorCubesGenerator(ProblemGenerator):
    """6.3.6 — Sum/difference of cubes."""

    @property
    def stage(self) -> str:
        return "6.3.6"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["factor_cubes"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        # CANNED-INSTANCE REPAIR 2026-08-01: `a` was 1..5 against a pinned
        # `x^3`, so the stage held 10 instances behind 4 phrasings. Now the cube
        # root of the leading term is drawn too (gcd(m, a) = 1 keeps the
        # factorisation the primitive one), and the variable cube appears on
        # BOTH sides of the sign -- `a^3 - m^3x^3` was literally
        # out-of-distribution before (generators/CLAUDE.md, commutative
        # coverage).
        rng = _rng if _rng is not None else random.Random()
        for _ in range(64):
            a = rng.randint(1, 20)
            m = rng.randint(1, 12)
            if gcd(m, a) == 1:
                break
        else:  # pragma: no cover - coprime pairs are dense
            a, m = 1, 1
        kind = rng.choice(["sum", "diff"])
        variable_first = rng.random() < 0.5

        plus = kind == "sum"
        head, tail = (P, M) if plus else (M, P)
        a3, a2 = a ** 3, a * a
        xterm = "x" if m == 1 else f"{_fmt(m)}x"
        xcube = "x^3" if m == 1 else f"{_fmt(m ** 3)}x^3"
        xsq = "x^2" if m == 1 else f"{_fmt(m * m)}x^2"
        cross = "x" if m * a == 1 else f"{_fmt(m * a)}x"

        xcube_id = "x^3" if m == 1 else f"({xterm})^3"
        if variable_first:
            expr = f"{xcube} {head} {_fmt(a3)}"
            identify = f"{xcube_id} {head} {_fmt(a)}^3"
            factor_1 = f"({xterm} {head} {_fmt(a)})"
            factor_2 = f"({xsq} {tail} {cross} {P} {_fmt(a2)})"
        else:
            expr = f"{_fmt(a3)} {head} {xcube}"
            identify = f"{_fmt(a)}^3 {head} {xcube_id}"
            factor_1 = f"({_fmt(a)} {head} {xterm})"
            factor_2 = f"({_fmt(a2)} {tail} {cross} {P} {xsq})"

        answer = f"{factor_1}{factor_2}"
        steps = [
            _step(expr, "restate"),
            _step(identify, "identify"),
            _step(answer, "factor"),
        ]

        return Problem(
            question_template=_factor_question(rng, expr),
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"FACTOR_QUERY": "FACTOR_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 4: Polynomial Division
# =============================================================================

@GeneratorRegistry.register("alg_polydiv_mono")
class AlgPolyDivMonoGenerator(ProblemGenerator):
    """6.4.1 — Monomial division."""

    @property
    def stage(self) -> str:
        return "6.4.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["polydiv_mono"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # Divisor: cx^m
        div_c = rng.randint(2, 6)
        div_deg = rng.randint(1, 2)
        # Quotient: 2-3 terms
        n_terms = rng.randint(2, 3)
        quot_terms = []
        for i in range(n_terms):
            c = rng.randint(1, 9)
            while math.gcd(c, div_c) != 1:
                c = rng.randint(1, 9)
            deg = n_terms - 1 - i
            quot_terms.append((c, deg))

        # Dividend = divisor × quotient
        dividend_terms = [(div_c * c, d + div_deg) for c, d in quot_terms]

        def mono_fmt(c, d):
            if d == 0:
                return _fmt(c)
            elif d == 1:
                return f"{_fmt(c)}x"
            else:
                return f"{_fmt(c)}x^{d}"

        def poly_fmt_terms(terms):
            parts = []
            for i, (c, d) in enumerate(terms):
                tok = mono_fmt(abs(c), d)
                if i == 0:
                    parts.append(f"{M}{tok}" if c < 0 else tok)
                else:
                    parts.append(f"{M} {tok}" if c < 0 else f"{P} {tok}")
            return " ".join(parts)

        div_str = dividend_terms
        divisor_str = mono_fmt(div_c, div_deg)
        dividend_str = poly_fmt_terms(div_str)
        quot_str = poly_fmt_terms(quot_terms)

        expr = f"({dividend_str}) {D} {divisor_str}"
        answer = quot_str

        steps = [_step(expr, "restate")]
        for (dc, dd), (qc, qd) in zip(dividend_terms, quot_terms):
            steps.append(_step(f"{mono_fmt(dc, dd)} {D} {divisor_str} {EQ} {mono_fmt(qc, qd)}", "divide_term"))
        steps.append(_step(answer, "result"))

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


def _polydiv_linear_steps(dividend_coeffs: list, divisor_root: int) -> Tuple[Tuple[ReasoningStep, ...], str]:
    """
    Long division of polynomial by (x - root) using synthetic-style scratchpad.
    dividend_coeffs: [a_n, ..., a_0] descending
    divisor_root: root r such that divisor = (x - r)
    Returns (steps, answer_str)
    """
    # Synthetic division
    n = len(dividend_coeffs)
    result = [dividend_coeffs[0]]
    for i in range(1, n):
        result.append(dividend_coeffs[i] + result[-1] * divisor_root)
    # last element should be 0 (remainder)
    remainder = result[-1]
    quot_coeffs = result[:-1]

    def poly_from_coeffs(coeffs):
        deg = len(coeffs) - 1
        parts = []
        for i, c in enumerate(coeffs):
            d = deg - i
            if c == 0:
                continue
            if d == 0:
                tok = _fmt(abs(c))
            elif d == 1:
                tok = f"{_fmt(abs(c))}x" if abs(c) != 1 else "x"
            else:
                tok = f"{_fmt(abs(c))}x^{d}" if abs(c) != 1 else f"x^{d}"
            if not parts:
                parts.append(f"{M}{tok}" if c < 0 else tok)
            else:
                parts.append(f"{M} {tok}" if c < 0 else f"{P} {tok}")
        return " ".join(parts) if parts else "0"

    dividend_str = poly_from_coeffs(dividend_coeffs)
    quot_str = poly_from_coeffs(quot_coeffs)
    # divisor string
    if divisor_root > 0:
        div_str = f"(x {M} {_fmt(divisor_root)})"
    elif divisor_root < 0:
        div_str = f"(x {P} {_fmt(abs(divisor_root))})"
    else:
        div_str = "x"

    expr = f"({dividend_str}) {D} {div_str}"
    steps = [_step(expr, "restate")]

    # Show long division steps
    deg = len(dividend_coeffs) - 1
    current = list(dividend_coeffs)
    for step_i in range(len(quot_coeffs)):
        lead = current[0]
        lead_deg = deg - step_i
        q_term_c = lead
        q_term_d = lead_deg - 1

        if q_term_d == 0:
            q_tok = _s(q_term_c)
        elif q_term_d == 1:
            q_tok = _coeff_str(q_term_c, "x", 1)
        else:
            q_tok = _coeff_str(q_term_c, "x", q_term_d)

        steps.append(_step(f"{poly_from_coeffs([lead] + [0]*lead_deg)} {D} x {EQ} {q_tok}", "divide_lead"))

        # Multiply and subtract
        mult = [lead, -lead * divisor_root]  # q_term * (x - root)
        mult_str = poly_from_coeffs([lead, -lead * divisor_root])
        remaining = [current[i + 1] + (-lead * divisor_root if i == 0 else 0) for i in range(len(current) - 1)]
        # actually just compute remainder after this step
        new_current = []
        for i in range(1, len(current)):
            if i == 1:
                new_current.append(current[i] + lead * divisor_root)
            else:
                new_current.append(current[i])
        steps.append(_step(f"({poly_from_coeffs(current)}) {M} ({mult_str}) {EQ} {poly_from_coeffs(new_current)}", "subtract"))
        current = new_current

    steps.append(_step(quot_str, "result"))
    return tuple(steps), quot_str


@GeneratorRegistry.register("alg_polydiv_linear")
class AlgPolyDivLinearGenerator(ProblemGenerator):
    """6.4.2 — Polynomial ÷ linear (degree 2-3 dividend)."""

    @property
    def stage(self) -> str:
        return "6.4.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["polydiv_linear"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # Pick root (for divisor x - root) and quotient
        root = _maybe_neg(rng, rng.randint(1, 6), 0.3)
        quot_deg = rng.randint(1, 2)
        quot_coeffs = [rng.randint(1, 9) for _ in range(quot_deg + 1)]
        # Multiply (x - root) × quotient to get dividend
        # divisor polynomial: [1, -root]
        divisor = [1, -root]
        # Multiply
        dividend = [0] * (len(divisor) + len(quot_coeffs) - 1)
        for i, a in enumerate(divisor):
            for j, b in enumerate(quot_coeffs):
                dividend[i + j] += a * b

        steps, answer = _polydiv_linear_steps(dividend, root)

        def poly_from_coeffs(coeffs):
            deg = len(coeffs) - 1
            parts = []
            for i, c in enumerate(coeffs):
                d = deg - i
                if c == 0:
                    continue
                if d == 0:
                    tok = _fmt(abs(c))
                elif d == 1:
                    tok = f"{_fmt(abs(c))}x" if abs(c) != 1 else "x"
                else:
                    tok = f"{_fmt(abs(c))}x^{d}" if abs(c) != 1 else f"x^{d}"
                if not parts:
                    parts.append(f"{M}{tok}" if c < 0 else tok)
                else:
                    parts.append(f"{M} {tok}" if c < 0 else f"{P} {tok}")
            return " ".join(parts) if parts else "0"

        dividend_str = poly_from_coeffs(dividend)
        if root > 0:
            div_str = f"(x {M} {_fmt(root)})"
        elif root < 0:
            div_str = f"(x {P} {_fmt(abs(root))})"
        else:
            div_str = "x"
        expr = f"({dividend_str}) {D} {div_str}"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_polydiv_higher")
class AlgPolyDivHigherGenerator(ProblemGenerator):
    """6.4.3 — Higher degree (degree 3-4 dividend)."""

    @property
    def stage(self) -> str:
        return "6.4.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["polydiv_higher"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        root = _maybe_neg(rng, rng.randint(1, 4), 0.3)
        quot_deg = rng.randint(2, 3)
        quot_coeffs = [rng.randint(1, 6) for _ in range(quot_deg + 1)]
        divisor = [1, -root]
        dividend = [0] * (len(divisor) + len(quot_coeffs) - 1)
        for i, a in enumerate(divisor):
            for j, b in enumerate(quot_coeffs):
                dividend[i + j] += a * b

        steps, answer = _polydiv_linear_steps(dividend, root)

        def poly_from_coeffs(coeffs):
            deg = len(coeffs) - 1
            parts = []
            for i, c in enumerate(coeffs):
                d = deg - i
                if c == 0:
                    continue
                if d == 0:
                    tok = _fmt(abs(c))
                elif d == 1:
                    tok = f"{_fmt(abs(c))}x" if abs(c) != 1 else "x"
                else:
                    tok = f"{_fmt(abs(c))}x^{d}" if abs(c) != 1 else f"x^{d}"
                if not parts:
                    parts.append(f"{M}{tok}" if c < 0 else tok)
                else:
                    parts.append(f"{M} {tok}" if c < 0 else f"{P} {tok}")
            return " ".join(parts) if parts else "0"

        dividend_str = poly_from_coeffs(dividend)
        if root > 0:
            div_str = f"(x {M} {_fmt(root)})"
        elif root < 0:
            div_str = f"(x {P} {_fmt(abs(root))})"
        else:
            div_str = "x"
        expr = f"({dividend_str}) {D} {div_str}"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 5: Quadratic Equations
# =============================================================================

@GeneratorRegistry.register("alg_quad_factor_simple")
class AlgQuadFactorSimpleGenerator(ProblemGenerator):
    """6.5.1 — Solve by factoring x^2 + bx + c = 0."""

    @property
    def stage(self) -> str:
        return "6.5.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["quad_factor_simple"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        r1 = _maybe_neg(rng, rng.randint(1, 9), 0.4)
        r2 = _maybe_neg(rng, rng.randint(1, 9), 0.4)
        b = -(r1 + r2)
        c = r1 * r2

        def signed_term(val, var=""):
            if val == 0:
                return ""
            if var:
                if val > 0:
                    return f"{P} {_fmt(val)}{var}"
                else:
                    return f"{M} {_fmt(abs(val))}{var}"
            else:
                return f"{P} {_fmt(val)}" if val > 0 else f"{M} {_fmt(abs(val))}"

        b_part = signed_term(b, "x")
        c_part = signed_term(c)
        parts = ["x^2"]
        if b_part:
            parts.append(b_part)
        if c_part:
            parts.append(c_part)
        expr = " ".join(parts) + " = 0"

        def factor_str(r):
            if r > 0:
                return f"(x {M} {_fmt(r)})"
            elif r < 0:
                return f"(x {P} {_fmt(abs(r))})"
            else:
                return "x"

        neg_r1 = -r1
        neg_r2 = -r2
        # roots are -(-r1) = r1? No: (x - r1)(x - r2) = 0 → x = r1, x = r2
        # but we want roots r1, r2 so factors are (x - r1)(x - r2)
        f1 = factor_str(r1)
        f2 = factor_str(r2)

        def root_str(r):
            return _s(r)

        steps = [
            _step(expr, "restate"),
            _step(f"p {T} q {EQ} {_s(c)}", "product"),
            _step(f"p {P} q {EQ} {_s(b)}", "sum"),
            _step(f"{f1}{f2} {EQ} 0", "factor"),
            _step(f"x {EQ} {_s(r1)}, x {EQ} {_s(r2)}", "solve"),
        ]
        answer = f"{_s(r1)}, {_s(r2)}"
        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=float(r1),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_quad_factor_lead")
class AlgQuadFactorLeadGenerator(ProblemGenerator):
    """6.5.2 — Solve by factoring ax^2 + bx + c = 0, a > 1."""

    @property
    def stage(self) -> str:
        return "6.5.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["quad_factor_lead"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # Pick (px + q)(rx + s) = 0, roots are -q/p and -s/r
        p = rng.randint(2, 5)
        r = rng.randint(1, 5)
        q = _maybe_neg(rng, rng.randint(1, 9), 0.4)
        s = _maybe_neg(rng, rng.randint(1, 9), 0.4)
        A = p * r
        B = p * s + q * r
        C = q * s

        def tri_str_eq(a, b, c):
            parts = [_coeff_str(a, "x", 2)]
            if b > 0:
                parts.append(f"{P} {_fmt(b)}x")
            elif b < 0:
                parts.append(f"{M} {_fmt(abs(b))}x")
            if c > 0:
                parts.append(f"{P} {_fmt(c)}")
            elif c < 0:
                parts.append(f"{M} {_fmt(abs(c))}")
            return " ".join(parts) + " = 0"

        expr = tri_str_eq(A, B, C)

        def lin_factor(a, b):
            if b > 0:
                return f"({_coeff_str(a, 'x', 1)} {P} {_fmt(b)})"
            elif b < 0:
                return f"({_coeff_str(a, 'x', 1)} {M} {_fmt(abs(b))})"
            else:
                return f"({_coeff_str(a, 'x', 1)})"

        f1 = lin_factor(p, q)
        f2 = lin_factor(r, s)

        # Roots: px + q = 0 → x = -q/p; rx + s = 0 → x = -s/r
        from fractions import Fraction
        root1 = Fraction(-q, p)
        root2 = Fraction(-s, r)

        def frac_str(fr):
            if fr.denominator == 1:
                return _s(fr.numerator)
            num, den = fr.numerator, fr.denominator
            if num < 0:
                return f"{M}\\frac{{{abs(num)}}}{{{den}}}"
            return f"\\frac{{{num}}}{{{den}}}"

        steps = [
            _step(expr, "restate"),
            _step(f"{f1}{f2} {EQ} 0", "factor"),
            _step(f"x {EQ} {frac_str(root1)}, x {EQ} {frac_str(root2)}", "solve"),
        ]
        answer = f"{frac_str(root1)}, {frac_str(root2)}"
        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=float(root1),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_quad_formula_rational")
class AlgQuadFormulaRationalGenerator(ProblemGenerator):
    """6.5.3 — Quadratic formula with rational roots."""

    @property
    def stage(self) -> str:
        return "6.5.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["quad_formula_rational"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        from fractions import Fraction
        # Pick two rational roots, construct ax^2 + bx + c
        # To get nice numbers: pick a in [1,4], roots r1 = p1/a, r2 = p2/a (integers)
        a = rng.randint(1, 3)
        r1 = _maybe_neg(rng, rng.randint(1, 9), 0.4)
        r2 = _maybe_neg(rng, rng.randint(1, 9), 0.4)
        # ax^2 - a(r1+r2)x + a*r1*r2 = 0
        B = -a * (r1 + r2)
        C = a * r1 * r2
        A = a

        disc = B * B - 4 * A * C
        # disc must be perfect square
        sqrt_disc = int(math.isqrt(abs(disc)))
        if sqrt_disc * sqrt_disc != abs(disc) or disc < 0:
            # fallback: pick simple roots
            r1, r2 = 2, -3
            A = 1
            B = -( r1 + r2)
            C = r1 * r2
            disc = B * B - 4 * A * C
            sqrt_disc = int(math.isqrt(disc))

        def tri_str_eq(a, b, c):
            parts = [_coeff_str(a, "x", 2) if a != 1 else "x^2"]
            if b > 0:
                parts.append(f"{P} {_fmt(b)}x")
            elif b < 0:
                parts.append(f"{M} {_fmt(abs(b))}x")
            if c > 0:
                parts.append(f"{P} {_fmt(c)}")
            elif c < 0:
                parts.append(f"{M} {_fmt(abs(c))}")
            return " ".join(parts) + " = 0"

        expr = tri_str_eq(A, B, C)
        two_a = 2 * A
        x1_num = -B + sqrt_disc
        x2_num = -B - sqrt_disc

        from fractions import Fraction
        x1 = Fraction(x1_num, two_a)
        x2 = Fraction(x2_num, two_a)

        def frac_str(fr):
            if fr.denominator == 1:
                return _s(fr.numerator)
            num, den = fr.numerator, fr.denominator
            if num < 0:
                return f"{M}\\frac{{{abs(num)}}}{{{den}}}"
            return f"\\frac{{{num}}}{{{den}}}"

        neg_b = -B
        four_ac = 4 * A * C
        disc_rhs = f"{_s(B * B)} {M} {_fmt(four_ac)}" if four_ac >= 0 else f"{_s(B * B)} {P} {_fmt(abs(four_ac))}"
        steps = [
            _step(expr, "restate"),
            _step(f"a {EQ} {_s(A)}, b {EQ} {_s(B)}, c {EQ} {_s(C)}", "identify"),
            _step(f"b^2 {M} 4ac {EQ} {disc_rhs} {EQ} {_s(disc)}", "discriminant"),
            _step(f"\\sqrt{{{disc}}} {EQ} {_s(sqrt_disc)}", "sqrt_disc"),
            _step(f"x {EQ} ({_s(neg_b)} \\pm {_s(sqrt_disc)}) {D} {_fmt(two_a)}", "formula"),
            _step(f"x {EQ} {frac_str(x1)}, x {EQ} {frac_str(x2)}", "solve"),
        ]
        answer = f"{frac_str(x1)}, {frac_str(x2)}"
        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=float(x1),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_quad_formula_irrational")
class AlgQuadFormulaIrrationalGenerator(ProblemGenerator):
    """6.5.4 — Quadratic formula with irrational roots."""

    @property
    def stage(self) -> str:
        return "6.5.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["quad_formula_irrational"]

    def _simplify_sqrt(self, n: int):
        """Return (coeff, radicand) such that sqrt(n) = coeff * sqrt(radicand)."""
        if n <= 0:
            return 1, n
        coeff = 1
        for p in range(2, int(math.isqrt(n)) + 1):
            while n % (p * p) == 0:
                coeff *= p
                n //= (p * p)
        return coeff, n

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # Pick a, b, c such that disc > 0 but not a perfect square
        attempts = 0
        while True:
            A = rng.randint(1, 3)
            B = _maybe_neg(rng, rng.randint(2, 8), 0.5)
            C = _maybe_neg(rng, rng.randint(1, 6), 0.4)
            disc = B * B - 4 * A * C
            if disc > 0 and int(math.isqrt(disc)) ** 2 != disc:
                break
            attempts += 1
            if attempts > 100:
                A, B, C = 1, 4, 1
                disc = 12
                break

        def tri_str_eq(a, b, c):
            parts = [_coeff_str(a, "x", 2) if a != 1 else "x^2"]
            if b > 0:
                parts.append(f"{P} {_fmt(b)}x")
            elif b < 0:
                parts.append(f"{M} {_fmt(abs(b))}x")
            if c > 0:
                parts.append(f"{P} {_fmt(c)}")
            elif c < 0:
                parts.append(f"{M} {_fmt(abs(c))}")
            return " ".join(parts) + " = 0"

        expr = tri_str_eq(A, B, C)

        coeff_sqrt, radicand = self._simplify_sqrt(disc)
        two_a = 2 * A
        neg_b = -B

        # Simplify the fraction: (neg_b ± coeff_sqrt * sqrt(radicand)) / two_a
        g1 = math.gcd(abs(neg_b), math.gcd(coeff_sqrt, two_a))
        nb_s = neg_b // g1
        cs_s = coeff_sqrt // g1
        ta_s = two_a // g1

        if cs_s == 1:
            sqrt_part = f"\\sqrt{{{radicand}}}"
        else:
            sqrt_part = f"{_fmt(cs_s)}\\sqrt{{{radicand}}}"

        if ta_s == 1:
            if nb_s == 0:
                x1_str = f"{P} {sqrt_part}"
                x2_str = f"{M} {sqrt_part}"
            else:
                x1_str = f"{_s(nb_s)} {P} {sqrt_part}"
                x2_str = f"{_s(nb_s)} {M} {sqrt_part}"
        else:
            if nb_s == 0:
                x1_str = f"{sqrt_part} {D} {_fmt(ta_s)}"
                x2_str = f"{M}{sqrt_part} {D} {_fmt(ta_s)}"
            else:
                x1_str = f"({_s(nb_s)} {P} {sqrt_part}) {D} {_fmt(ta_s)}"
                x2_str = f"({_s(nb_s)} {M} {sqrt_part}) {D} {_fmt(ta_s)}"

        answer = f"{x1_str}, {x2_str}"

        four_ac_irr = 4 * A * C
        disc_rhs_irr = f"{_s(B * B)} {M} {_fmt(four_ac_irr)}" if four_ac_irr >= 0 else f"{_s(B * B)} {P} {_fmt(abs(four_ac_irr))}"
        steps = [
            _step(expr, "restate"),
            _step(f"a {EQ} {_s(A)}, b {EQ} {_s(B)}, c {EQ} {_s(C)}", "identify"),
            _step(f"b^2 {M} 4ac {EQ} {disc_rhs_irr} {EQ} {_s(disc)}", "discriminant"),
            _step(f"\\sqrt{{{disc}}} {EQ} {coeff_sqrt}\\sqrt{{{radicand}}}", "simplify_sqrt"),
            _step(f"x {EQ} ({_s(neg_b)} \\pm {coeff_sqrt}\\sqrt{{{radicand}}}) {D} {_fmt(two_a)}", "formula"),
            _step(f"x {EQ} {x1_str}", "root1"),
            _step(f"x {EQ} {x2_str}", "root2"),
        ]

        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_quad_lg")
class AlgQuadLgGenerator(ProblemGenerator):
    """6.5.5 — Quadratic with larger coefficients (2-digit)."""

    @property
    def stage(self) -> str:
        return "6.5.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["quad_lg"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # Pick integer roots (possibly large), then build equation
        r1 = _maybe_neg(rng, rng.randint(10, 50), 0.4)
        r2 = _maybe_neg(rng, rng.randint(10, 50), 0.4)
        A = 1
        B = -(r1 + r2)
        C = r1 * r2

        disc = B * B - 4 * A * C
        sqrt_disc = int(math.isqrt(abs(disc))) if disc >= 0 else 0

        def tri_str_eq(a, b, c):
            parts = ["x^2"]
            if b > 0:
                parts.append(f"{P} {_fmt(b)}x")
            elif b < 0:
                parts.append(f"{M} {_fmt(abs(b))}x")
            if c > 0:
                parts.append(f"{P} {_fmt(c)}")
            elif c < 0:
                parts.append(f"{M} {_fmt(abs(c))}")
            return " ".join(parts) + " = 0"

        expr = tri_str_eq(A, B, C)
        neg_b = -B
        two_a = 2

        steps = [
            _step(expr, "restate"),
            _step(f"a {EQ} 1, b {EQ} {_s(B)}, c {EQ} {_s(C)}", "identify"),
            _step(f"b^2 {M} 4ac {EQ} {_fmt(B * B)} {M} {_fmt(4 * C)} {EQ} {_s(disc)}", "discriminant"),
            _step(f"\\sqrt{{{_s(disc)}}} {EQ} {_s(sqrt_disc)}", "sqrt"),
            _step(f"x {EQ} ({_s(neg_b)} \\pm {_s(sqrt_disc)}) {D} {_fmt(two_a)}", "formula"),
            _step(f"x {EQ} {_s(r1)}, x {EQ} {_s(r2)}", "solve"),
        ]
        answer = f"{_s(r1)}, {_s(r2)}"
        return Problem(
            question_template=f"{{{{SOLVE_QUERY}}}} ${expr}$?",
            answer=answer,
            numeric_answer=float(r1),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


# =============================================================================
# Phase 6: Systems of Equations
# =============================================================================

@GeneratorRegistry.register("alg_system_sub")
class AlgSystemSubGenerator(ProblemGenerator):
    """6.6.1 — Substitution method."""

    @property
    def stage(self) -> str:
        return "6.6.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["system_sub"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        # y = ax + b, cx + dy = e
        x = _maybe_neg(rng, rng.randint(1, 9), 0.3)
        y = _maybe_neg(rng, rng.randint(1, 9), 0.3)
        a = _maybe_neg(rng, rng.randint(1, 5), 0.3)
        b = y - a * x
        # The second equation cx + dy = e must be INDEPENDENT of y = ax + b; otherwise the
        # system is dependent (infinitely many solutions on the line) and the single seeded
        # (x, y) is not the unique answer. Independence <=> net x-coeff (c + d*a) != 0.
        while True:
            c = rng.randint(1, 5)
            d = rng.randint(1, 5)
            if c + d * a != 0:
                break
        e = c * x + d * y

        # y = ax + b display
        def eq1_str():
            if a == 0:
                return f"y {EQ} {_s(b)}"
            a_part = _coeff_str(a, "x", 1)
            if b > 0:
                return f"y {EQ} {a_part} {P} {_fmt(b)}"
            elif b < 0:
                return f"y {EQ} {a_part} {M} {_fmt(abs(b))}"
            else:
                return f"y {EQ} {a_part}"

        # cx + dy = e display
        def eq2_str():
            lhs = f"{_fmt(c)}x {P} {_fmt(d)}y"
            return f"{lhs} {EQ} {_s(e)}"

        eq1 = eq1_str()
        eq2 = eq2_str()
        expr = f"{eq1}, {eq2}"

        # substituted equation: cx + d(ax + b) = e
        net_x_coeff = c + d * a
        net_const = d * b
        rhs_after_sub = e - net_const
        # net_x_coeff * x = rhs_after_sub

        sub_lhs = f"{_fmt(c)}x {P} {_fmt(d)}({eq1_str().split(EQ)[1].strip()})"

        steps = [
            _step(eq1, "eq1"),
            _step(eq2, "eq2"),
            _step(sub_lhs + f" {EQ} {_s(e)}", "substitute"),
        ]

        # Show expansion
        if d * a != 0:
            expanded = f"{_fmt(c)}x {P} {_coeff_str(d * a, 'x', 1)}"
            if d * b > 0:
                expanded += f" {P} {_fmt(d * b)}"
            elif d * b < 0:
                expanded += f" {M} {_fmt(abs(d * b))}"
            steps.append(_step(f"{expanded} {EQ} {_s(e)}", "expand"))

        steps.append(_step(f"{_coeff_str(net_x_coeff, 'x', 1)} {P} {_s(net_const)} {EQ} {_s(e)}", "combine"))
        steps.append(_step(f"{_coeff_str(net_x_coeff, 'x', 1)} {EQ} {_s(rhs_after_sub)}", "isolate"))
        steps.append(_step(f"x {EQ} {_s(x)}", "solve_x"))
        steps.append(_step(f"y {EQ} {_s(a)} {T} {_s(x)} {P} {_s(b)} {EQ} {_s(y)}", "solve_y"))

        answer = f"x {EQ} {_s(x)}, y {EQ} {_s(y)}"
        return Problem(
            question_template=_system_question(rng, eq1, eq2),
            answer=answer,
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_system_elim")
class AlgSystemElimGenerator(ProblemGenerator):
    """6.6.2 — Elimination method."""

    @property
    def stage(self) -> str:
        return "6.6.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["system_elim"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        x = _maybe_neg(rng, rng.randint(1, 9), 0.3)
        y = _maybe_neg(rng, rng.randint(1, 9), 0.3)
        a1 = rng.randint(1, 5)
        # y-coefficient that cancels: b1 and b2 = -b1
        b1 = rng.randint(1, 5)
        b2 = -b1
        a2 = rng.randint(1, 5)
        e1 = a1 * x + b1 * y
        e2 = a2 * x + b2 * y

        def eq_str(a, b, e):
            ax = _coeff_str(a, "x", 1)
            by = _coeff_str(abs(b), "y", 1)
            if b > 0:
                return f"{ax} {P} {by} {EQ} {_s(e)}"
            else:
                return f"{ax} {M} {by} {EQ} {_s(e)}"

        eq1 = eq_str(a1, b1, e1)
        eq2 = eq_str(a2, b2, e2)

        sum_x = a1 + a2
        sum_e = e1 + e2

        steps = [
            _step(eq1, "eq1"),
            _step(eq2, "eq2"),
            _step(f"{P} {AR} {_fmt(sum_x)}x {EQ} {_s(sum_e)}", "add_eqs"),
            _step(f"x {EQ} {_s(sum_e)} {D} {_fmt(sum_x)}", "divide"),
            _step(f"x {EQ} {_s(x)}", "solve_x"),
            _step(f"{_fmt(a1)}({_s(x)}) {P} {_coeff_str(b1, 'y', 1)} {EQ} {_s(e1)}", "back_sub"),
            # Keep the unit y-coefficient explicit ("1y") so the isolate_y line
            # (1y = value) stays distinct from the solve_y result line (y = value).
            _step(f"{'1y' if b1 == 1 else _coeff_str(b1, 'y', 1)} {EQ} {_s(e1 - a1 * x)}", "isolate_y"),
            _step(f"y {EQ} {_s(y)}", "solve_y"),
        ]
        answer = f"x {EQ} {_s(x)}, y {EQ} {_s(y)}"
        return Problem(
            question_template=_system_question(rng, eq1, eq2),
            answer=answer,
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_system_general")
class AlgSystemGeneralGenerator(ProblemGenerator):
    """6.6.3 — General 2x2 systems."""

    @property
    def stage(self) -> str:
        return "6.6.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "system_general",
            "system_general_eliminate_x",
            "system_general_eliminate_y",
            "system_general_zero_solution",
            "system_general_negative_solution",
            "system_general_boundary_coefficients",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        if problem_type not in self.problem_types:
            problem_type = rng.choice(self.problem_types[1:])

        if problem_type == "system_general_zero_solution":
            x, y = rng.choice([(0, rng.randint(1, 9)), (rng.randint(1, 9), 0)])
            elimination = rng.choice(["x", "y"])
        elif problem_type == "system_general_negative_solution":
            x = -rng.randint(1, 9)
            y = _maybe_neg(rng, rng.randint(1, 9), 0.5)
            elimination = rng.choice(["x", "y"])
        else:
            x = _maybe_neg(rng, rng.randint(1, 9), 0.3)
            y = _maybe_neg(rng, rng.randint(1, 9), 0.3)
            elimination = "y" if problem_type == "system_general_eliminate_y" else "x"

        if problem_type == "system_general_boundary_coefficients":
            a1, b1, a2, b2 = rng.choice([(5, 4, 4, 5), (1, 5, 5, 2), (5, 1, 2, 5)])
            elimination = rng.choice(["x", "y"])
        else:
            while True:
                a1 = rng.randint(1, 5)
                b1 = rng.randint(1, 5)
                a2 = rng.randint(1, 5)
                b2 = rng.randint(1, 5)
                if a1 * b2 - a2 * b1 != 0:
                    break
        e1 = a1 * x + b1 * y
        e2 = a2 * x + b2 * y

        def eq_str(a, b, e):
            return f"{_coeff_str(a, 'x', 1)} {P} {_fmt(b)}y {EQ} {_s(e)}"

        eq1 = eq_str(a1, b1, e1)
        eq2 = eq_str(a2, b2, e2)

        if elimination == "y":
            m1 = b2
            m2 = b1
            scaled_eq1 = f"{_fmt(a1 * m1)}x {P} {_fmt(b1 * m1)}y {EQ} {_s(e1 * m1)}"
            scaled_eq2 = f"{_fmt(a2 * m2)}x {P} {_fmt(b2 * m2)}y {EQ} {_s(e2 * m2)}"
            net_x = a1 * m1 - a2 * m2
            net_e = e1 * m1 - e2 * m2
            steps = [
                _step(eq1, "eq1"),
                _step(eq2, "eq2"),
                _step(f"{T}{_fmt(m1)} {AR} {scaled_eq1}", "scale_eq1"),
                _step(f"{T}{_fmt(m2)} {AR} {scaled_eq2}", "scale_eq2"),
                _step(f"{M} {AR} {_s(net_x)}x {EQ} {_s(net_e)}", "subtract"),
                _step(f"x {EQ} {_s(net_e)} {D} {_s(net_x)}", "divide_x"),
                _step(f"x {EQ} {_s(x)}", "solve_x"),
                _step(f"{_fmt(a1)}({_s(x)}) {P} {_coeff_str(b1, 'y', 1)} {EQ} {_s(e1)}", "back_sub"),
                _step(f"y {EQ} {_s(y)}", "solve_y"),
            ]
        else:
            m1 = a2
            m2 = a1
            new_b1 = b1 * m1
            new_b2 = b2 * m2
            new_e1 = e1 * m1
            new_e2 = e2 * m2
            net_b = new_b1 - new_b2
            net_e = new_e1 - new_e2

            scaled_eq1 = f"{_fmt(a1 * m1)}x {P} {_fmt(new_b1)}y {EQ} {_s(new_e1)}"
            scaled_eq2 = f"{_fmt(a2 * m2)}x {P} {_fmt(new_b2)}y {EQ} {_s(new_e2)}"

            steps = [
                _step(eq1, "eq1"),
                _step(eq2, "eq2"),
                _step(f"{T}{_fmt(m1)} {AR} {scaled_eq1}", "scale_eq1"),
                _step(f"{T}{_fmt(m2)} {AR} {scaled_eq2}", "scale_eq2"),
                _step(f"{M} {AR} {_s(net_b)}y {EQ} {_s(net_e)}", "subtract"),
                _step(f"y {EQ} {_s(net_e)} {D} {_s(net_b)}", "divide_y"),
                _step(f"y {EQ} {_s(y)}", "solve_y"),
                _step(f"{_coeff_str(a1, 'x', 1)} {P} {_fmt(b1)}({_s(y)}) {EQ} {_s(e1)}", "back_sub"),
                _step(f"x {EQ} {_s(x)}", "solve_x"),
            ]
        answer = f"x {EQ} {_s(x)}, y {EQ} {_s(y)}"
        return Problem(
            # The elimination direction (random for several problem types) drives
            # the derivation, so it is declared in the question — the trace stays
            # knowable, and both elimination directions remain in coverage.
            question_template=_system_question_elim(rng, eq1, eq2, elimination),
            answer=answer,
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()


@GeneratorRegistry.register("alg_system_lg")
class AlgSystemLgGenerator(ProblemGenerator):
    """6.6.4 — Systems with larger coefficients."""

    @property
    def stage(self) -> str:
        return "6.6.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["system_lg"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        x = _maybe_neg(rng, rng.randint(10, 99), 0.3)
        y = _maybe_neg(rng, rng.randint(10, 99), 0.3)
        a1 = rng.randint(10, 50)
        b1 = rng.randint(10, 50)
        a2 = rng.randint(10, 50)
        b2 = rng.randint(10, 50)
        e1 = a1 * x + b1 * y
        e2 = a2 * x + b2 * y

        def eq_str(a, b, e):
            return f"{_coeff_str(a, 'x', 1)} {P} {_fmt(b)}y {EQ} {_s(e)}"

        eq1 = eq_str(a1, b1, e1)
        eq2 = eq_str(a2, b2, e2)

        m1 = a2
        m2 = a1
        new_b1 = b1 * m1
        new_b2 = b2 * m2
        new_e1 = e1 * m1
        new_e2 = e2 * m2
        net_b = new_b1 - new_b2
        net_e = new_e1 - new_e2

        scaled_eq1 = f"{_fmt(a1 * m1)}x {P} {_fmt(new_b1)}y {EQ} {_s(new_e1)}"
        scaled_eq2 = f"{_fmt(a2 * m2)}x {P} {_fmt(new_b2)}y {EQ} {_s(new_e2)}"

        steps = [
            _step(eq1, "eq1"),
            _step(eq2, "eq2"),
            _step(f"{T}{_fmt(m1)} {AR} {scaled_eq1}", "scale_eq1"),
            _step(f"{T}{_fmt(m2)} {AR} {scaled_eq2}", "scale_eq2"),
            _step(f"{M} {AR} {_fmt(net_b)}y {EQ} {_s(net_e)}", "subtract"),
            _step(f"y {EQ} {_s(net_e)} {D} {_fmt(net_b)}", "divide_y"),
            _step(f"y {EQ} {_s(y)}", "solve_y"),
            _step(f"{_coeff_str(a1, 'x', 1)} {P} {_fmt(b1)}({_s(y)}) {EQ} {_s(e1)}", "back_sub"),
            _step(f"x {EQ} {_s(x)}", "solve_x"),
        ]
        answer = f"x {EQ} {_s(x)}, y {EQ} {_s(y)}"
        return Problem(
            question_template=_system_question(rng, eq1, eq2),
            answer=answer,
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return ()
