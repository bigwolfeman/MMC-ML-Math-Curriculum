"""Exact certification oracles for stages 32 and 33 linear algebra.

Rewritten for the 2026-07-19 trace grammar: the structured operands travel on
``Problem.cert_payload`` (b64 JSON) rather than an in-trace ``given: family=``
line, and the answer is compared against ``problem.answer`` (the ``prove_leaf:
answer=`` line is gone). All recomputation is exact via ``utils/exact_linear``;
answers are formatted with the SAME ``lit_*`` helpers the generator uses, so a
verified answer is byte-identical by construction and a fabricated one refutes.
A legacy fallback keeps the old ``given: family=`` surface parseable.
"""

from __future__ import annotations

import ast
import base64
import json
import re
from fractions import Fraction
from math import isqrt
from typing import Any

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import OracleCertification, refuted_check, unknown_check, verified_check
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.utils import exact_linear as xl
from itertools import combinations

_BACKEND = "python-linear-algebra-oracle"


def _det_laplace(sub: list[list[Fraction]]) -> Fraction:
    """Recursive cofactor-expansion determinant.

    A deliberately SEPARATE reimplementation from ``xl.det`` (row reduction) so
    the minor-based rank below shares no computation with the exact-linear
    library. Tiny matrices only (leaves are 2x2), so cofactor expansion is cheap.
    """
    n = len(sub)
    if n == 1:
        return sub[0][0]
    if n == 2:
        return sub[0][0] * sub[1][1] - sub[0][1] * sub[1][0]
    total = Fraction(0)
    for col in range(n):
        minor = [[sub[r][c] for c in range(n) if c != col] for r in range(1, n)]
        total += ((-1) ** col) * sub[0][col] * _det_laplace(minor)
    return total


def _minor_rank(rows) -> int:
    """Independent rank via largest nonzero minor.

    Does NOT call ``xl.rank`` (Gaussian elimination). The rank is the size of the
    largest square submatrix with nonzero determinant, computed here by cofactor
    expansion. This makes the rank/dim leaf a genuinely independent recompute so
    the det/eig leaf and the rank leaf are both truly independent (a bug or a
    tamper in one cannot be masked by the other)."""
    matrix_rows = [list(row) for row in rows]
    m = len(matrix_rows)
    n = len(matrix_rows[0]) if m else 0
    for k in range(min(m, n), 0, -1):
        for row_sel in combinations(range(m), k):
            for col_sel in combinations(range(n), k):
                sub = [[matrix_rows[r][c] for c in col_sel] for r in row_sel]
                if _det_laplace(sub) != 0:
                    return k
    return 0


def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    if not trace_report.valid or str(problem.stage).split(".", 1)[0] not in {"32", "33"}:
        return OracleCertification()
    parsed = _parse(problem)
    if parsed is None:
        return _unknown("linear_algebra_oracle", "linear-algebra payload was not parseable")
    check_id, data = parsed
    if data.get("family") in {"linear_assembly", "linear_concept_assembly"}:
        return _certify_assembly(problem, data)
    try:
        expected = _expected(data)
    except Exception as exc:
        return _refuted(check_id, f"linear algebra recomputation failed: {exc}")
    if problem.answer != expected:
        return _refuted(check_id, f"answer {problem.answer!r} does not match recomputed {expected!r}")
    details = (f"expected={expected}",)
    leaf = data.get("leaf")
    if isinstance(leaf, str):
        details = (f"certifies_leaf={leaf}",) + details
    return _verified(check_id, f"exact linear-algebra oracle recomputed {data['family']}", details=details)


def _certify_assembly(problem: Problem, data: dict[str, Any]) -> OracleCertification:
    """Honest 2-leaf assembly (32.12 / 33.12): recompute each leaf INDEPENDENTLY
    via the exact-linear library and emit one verified check per leaf (bound by
    the trace's ``verified_by`` lines), so proof_graph promotes the two-leaf DAG
    to C3. A fabricated answer or a tampered leaf value refutes."""
    family = data["family"]
    try:
        matrix = xl.matrix(data["A"])
        if family == "linear_assembly":
            det = xl.lit_scalar(xl.det(matrix))
            # L_rank recomputed by an INDEPENDENT minor-based rank (not xl.rank),
            # so det (xl.det) and rank (minor-based) share no computation.
            rank = _minor_rank(matrix)
            expected = f"det={det},rank={rank}"
            leaf_checks = (
                ("linear_det_leaf", "L_det", f"det={det}"),
                ("linear_rank_leaf", "L_rank", f"rank={rank}"),
            )
        else:
            l1, l2 = _int_eigs(matrix)
            # L_dim recomputed by an INDEPENDENT minor-based rank (not xl.rank),
            # so eig (trace+det via _int_eigs) and dim (minor-based) are independent.
            rank = _minor_rank(matrix)
            expected = f"dim={rank},eig={xl.lit_scalar(l1)},{xl.lit_scalar(l2)}"
            leaf_checks = (
                ("linear_dim_leaf", "L_dim", f"dim={rank}"),
                ("linear_eig_leaf", "L_eig", f"eig={xl.lit_scalar(l1)},{xl.lit_scalar(l2)}"),
            )
    except Exception as exc:
        return _refuted(family, f"linear algebra assembly recomputation failed: {exc}")
    if problem.answer != expected:
        return _refuted(family, f"answer {problem.answer!r} does not match recomputed {expected!r}")
    checks = tuple(
        verified_check(
            id=check_id,
            backend=_BACKEND,
            kind="exact_linear_algebra_oracle",
            message=f"assembly leaf {leaf_id} recomputed independently",
            details=(f"certifies_leaf={leaf_id}", detail),
        )
        for check_id, leaf_id, detail in leaf_checks
    )
    return OracleCertification(checks=checks, achieved_level=CertificationLevel.C2_PROOF_LEAF)


def _int_eigs(matrix) -> tuple[Fraction, Fraction]:
    tr = matrix[0][0] + matrix[1][1]
    det = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    disc = tr * tr - 4 * det
    if disc < 0:
        raise ValueError("complex eigenvalues")
    disc_int = int(disc)
    r = isqrt(disc_int)
    if r * r != disc_int:
        raise ValueError("non-integer eigenvalues")
    l1 = (tr - r) / 2
    l2 = (tr + r) / 2
    return l1, l2


def _expected(data: dict[str, Any]) -> str:
    family = data["family"]
    if family == "vector_affine":
        result = xl.vector_add(xl.vector(data["v"]), xl.scalar_vector(xl.q(data["scalar"]), xl.vector(data["w"])))
        return xl.lit_vector(result)
    if family == "dot_plus_norm2":
        v, w = xl.vector(data["v"]), xl.vector(data["w"])
        return xl.lit_scalar(xl.dot(v, w) + xl.norm_squared(v))
    if family == "matrix_affine":
        result = xl.matrix_add(xl.matrix(data["A"]), xl.scalar_matrix(xl.q(data["scalar"]), xl.matrix(data["B"])))
        return xl.lit_matrix(result)
    if family == "matrix_multiply":
        try:
            return xl.lit_matrix(xl.matmul(xl.matrix(data["A"]), xl.matrix(data["B"])))
        except ValueError:
            return "rejected:incompatible_dimensions"
    if family == "linear_system":
        try:
            return xl.lit_point(xl.solve_unique(xl.matrix(data["A"]), xl.vector(data["b"])))
        except ValueError as exc:
            if "inconsistent" in str(exc):
                return "rejected:inconsistent_system"
            matrix = xl.matrix(data["A"])
            if xl.rank(matrix) < xl.cols_count(matrix):
                return "rejected:nonunique_system"
            raise
    if family == "rref":
        return xl.lit_matrix(xl.rref(xl.matrix(data["A"]))[0])
    if family == "determinant":
        return xl.lit_scalar(xl.det(xl.matrix(data["A"])))
    if family == "inverse2":
        matrix = xl.matrix(data["A"])
        if xl.det(matrix) == 0:
            return "rejected:singular_matrix"
        return xl.lit_matrix(xl.inverse2(matrix))
    if family == "rank_nullity":
        matrix = xl.matrix(data["A"])
        rank = xl.rank(matrix)
        return f"rank={rank},nullity={xl.cols_count(matrix) - rank}"
    if family == "linear_image":
        return xl.lit_vector(xl.matvec(xl.matrix(data["A"]), xl.vector(data["x"])))
    if family == "span_membership":
        # The answer is a CERTIFICATE, not a verdict: the coefficients that
        # express the target, or the determinant proving none exist. Recomputed
        # here from the raw columns so this stays an independent check.
        c1, c2 = (xl.vector(column) for column in data["columns"])
        target = xl.vector(data["target"])
        det = c1[0] * c2[1] - c1[1] * c2[0]
        if det != 0:
            s_coef = (target[0] * c2[1] - target[1] * c2[0]) / det
            u_coef = (c1[0] * target[1] - c1[1] * target[0]) / det
            return f"yes,c=({xl.lit_scalar(s_coef)},{xl.lit_scalar(u_coef)})"
        # Dependent columns: c2 is redundant, so the declared convention gives
        # it coefficient 0 and the target must be a multiple of c1 alone.
        pivot = 0 if c1[0] != 0 else 1
        if c1[pivot] == 0:  # c1 is the zero vector; span is {0} (or c2's line)
            return "no,det_t=0" if any(target) else "yes,c=(0,0)"
        m = target[pivot] / c1[pivot]
        if (m * c1[0], m * c1[1]) == (target[0], target[1]):
            return f"yes,c=({xl.lit_scalar(m)},0)"
        return f"no,det_t={xl.lit_scalar(c1[0] * target[1] - c1[1] * target[0])}"
    if family == "linear_assembly":
        matrix = xl.matrix(data["A"])
        return f"det={xl.lit_scalar(xl.det(matrix))},rank={xl.rank(matrix)}"
    if family == "linear_independence":
        # Verdict plus witness: the determinant when independent, and the
        # multiplier exhibiting the dependency when not (det is always 0 there,
        # so it certifies nothing).
        c1, c2 = (xl.vector(column) for column in data["columns"])
        det = c1[0] * c2[1] - c1[1] * c2[0]
        if det != 0:
            return f"yes,det={xl.lit_scalar(det)}"
        pivot = 0 if c1[0] != 0 else 1
        if c1[pivot] == 0:
            raise ValueError("linear_independence: c1 is the zero vector")
        return f"no,k={xl.lit_scalar(c2[pivot] / c1[pivot])}"
    if family == "basis_dimension":
        columns = tuple(xl.vector(column) for column in data["columns"])
        rank = xl.rank(xl.transpose(tuple(columns)))
        return f"{'basis' if rank == len(columns) else 'not_basis'},dim={rank}"
    if family == "change_basis":
        return xl.lit_vector(xl.solve_unique(xl.matrix(data["B"]), xl.vector(data["x"])))
    if family == "eigenvalues_2x2":
        l1, l2 = _int_eigs(xl.matrix(data["A"]))
        return f"{xl.lit_scalar(l1)},{xl.lit_scalar(l2)}"
    if family == "eigenvalues_rational_2x2":
        l1, l2 = xl.eig_2x2_rational(xl.matrix(data["A"]))
        return f"{xl.lit_scalar(l1)},{xl.lit_scalar(l2)}"
    if family == "normalized_eigenvector":
        matrix_a = xl.matrix(data["A"])
        lam = xl.q(data["lambda_"])
        shifted = xl.matrix_add(matrix_a, xl.scalar_matrix(-lam, xl.identity(2)))
        if xl.det(shifted) != 0:  # lam is not actually an eigenvalue
            return "rejected:not_eigenvalue"
        a, b = xl.primitive_int_vector(xl.eigenvector_2x2(matrix_a, lam))
        return xl.lit_unit_eigenvector(a, b)
    if family == "eigenvector":
        # Verdict plus witness: Av when the claim holds, the residual Av−λv
        # when it does not. The residual IS the counterexample.
        matrix = xl.matrix(data["A"])
        lam = xl.q(data["lambda_"])
        vector = xl.vector(data["v"])
        av = xl.matvec(matrix, vector)
        residual = xl.vector_add(av, xl.scalar_vector(-lam, vector))
        if xl.is_zero_vector(residual) and not xl.is_zero_vector(vector):
            return f"yes,Av={xl.lit_vector(av)}"
        return f"no,r={xl.lit_vector(residual)}"
    if family == "diagonalization":
        # Verdict plus witness. A=PDP⁻¹ iff AP=PD, and comparing the products
        # avoids inverting P; the residual AP−PD is the counterexample.
        matrix = xl.matrix(data["A"])
        p = xl.matrix(data["P"])
        dmat = xl.matrix(data["D"])
        if xl.det(p) == 0:
            return "no,detP=0"
        ap = xl.matmul(matrix, p)
        pd = xl.matmul(p, dmat)
        if ap == pd:
            return f"yes,AP={xl.lit_matrix(ap)}"
        residual = xl.matrix_add(ap, xl.scalar_matrix(Fraction(-1), pd))
        return f"no,R={xl.lit_matrix(residual)}"
    if family == "projection":
        return xl.lit_vector(xl.projection(xl.vector(data["u"]), xl.vector(data["v"])))
    if family == "gram_schmidt":
        first, second = (xl.vector(value) for value in data["vectors"])
        proj = xl.projection(first, second)
        u2 = xl.vector_add(second, xl.scalar_vector(Fraction(-1), proj))
        return xl.lit_matrix((first, u2))
    if family == "least_squares":
        matrix = xl.matrix(data["A"])
        rhs = xl.vector(data["b"])
        normal_a = xl.matmul(xl.transpose(matrix), matrix)
        normal_b = xl.matvec(xl.transpose(matrix), rhs)
        return xl.lit_scalar(xl.solve_unique(normal_a, normal_b)[0])
    if family == "quadratic_form":
        matrix = xl.matrix(data["A"])
        vector = xl.vector(data["x"])
        return xl.lit_scalar(xl.dot(vector, xl.matvec(matrix, vector)))
    if family == "positive_definite_2x2":
        # Verdict plus witness, uniform in both branches: the two leading
        # principal minors ARE Sylvester's criterion, so the pair certifies the
        # verdict either way.
        matrix = xl.matrix(data["A"])
        m1, m2 = matrix[0][0], xl.det(matrix)
        verdict = "yes" if m1 > 0 and m2 > 0 else "no"
        return f"{verdict},m=({xl.lit_scalar(m1)},{xl.lit_scalar(m2)})"
    if family == "linear_concept_assembly":
        matrix = xl.matrix(data["A"])
        l1, l2 = _int_eigs(matrix)
        return f"dim={xl.rank(matrix)},eig={xl.lit_scalar(l1)},{xl.lit_scalar(l2)}"
    raise ValueError(f"unsupported linear algebra family {family!r}")


def _decode(payload: str) -> Any:
    text = payload.strip()
    if text.startswith("b64:"):
        text = base64.urlsafe_b64decode(text[4:].encode("ascii")).decode("utf-8")
    return json.loads(text)


def _parse(problem: Problem) -> tuple[str, dict[str, Any]] | None:
    cert_payload = getattr(problem, "cert_payload", None)
    if cert_payload:
        try:
            data = _decode(cert_payload)
        except Exception:
            data = None
        if isinstance(data, dict) and "family" in data:
            return data["family"], data
    # Legacy fallback: in-trace ``given: family=`` + ``verified_by:`` surface.
    lines = tuple(step.content.strip() for step in problem.steps)
    given = next((line for line in lines if line.startswith("given: family=")), None)
    verified = next((line for line in lines if line.startswith("verified_by:")), None)
    if given is None or verified is None:
        return None
    check_match = re.search(r"<- ([a-z0-9_]+)", verified)
    if check_match is None:
        return None
    return check_match.group(1), _parse_given(given)


def _parse_given(line: str) -> dict[str, Any]:
    parts = [part.strip() for part in line.removeprefix("given:").split(";")]
    result: dict[str, Any] = {}
    for part in parts:
        key, sep, value = part.partition("=")
        if not sep:
            continue
        key = key.strip()
        value = value.strip()
        result[key] = value if key == "family" else ast.literal_eval(value)
    return result


def _verified(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(verified_check(id=id, backend=_BACKEND, kind="exact_linear_algebra_oracle", message=message, details=details),),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _refuted(id: str, message: str) -> OracleCertification:
    return OracleCertification(checks=(refuted_check(id=id, backend=_BACKEND, kind="exact_linear_algebra_oracle", message=message),))


def _unknown(id: str, message: str) -> OracleCertification:
    return OracleCertification(checks=(unknown_check(id=id, backend=_BACKEND, kind="exact_linear_algebra_oracle", message=message),))
