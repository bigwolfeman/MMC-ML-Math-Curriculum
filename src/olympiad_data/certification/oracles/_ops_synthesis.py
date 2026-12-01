"""verified_goal ops for stages 83 (cross-domain synthesis II) and 84 (broad
proof and verification capstone).

Recompute specs: PLAN §3.12. Epistemic scope (PLAN §2/84 honest-scope note):
``hypothesis_ledger_bind`` and ``induction_certificate`` certify finite
instances and ledger structure, not universally quantified theorems; the
declared instance values are recomputed so a wrong instance refutes.
``exhaustive_residue_cases`` IS a complete proof for modular statements —
every residue class is replayed and completeness of the case list is enforced.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from olympiad_data.certification.oracles._ops_util import (
    OpFn,
    as_bool,
    as_int,
    as_str,
    rat,
    rat_list,
    rat_or_int,
    require,
)

_MAX_INDUCTION_WINDOW = 30
_MAX_MODULUS = 24


def _vec2(value: Any, label: str) -> list[Fraction]:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{label} must be a 2-vector")
    return [rat_or_int(part, f"{label}[{index}]") for index, part in enumerate(value)]


def _mat2(value: Any, label: str) -> list[list[Fraction]]:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{label} must be a 2x2 matrix")
    return [_vec2(row, f"{label}[{index}]") for index, row in enumerate(value)]


# ---------------------------------------------------------------------------
# Stage 83 — cross-domain synthesis
# ---------------------------------------------------------------------------


def _cov_matrix_psd(check: dict[str, Any]) -> None:
    """Exact moments -> covariance matrix; 2x2 PSD gate via diagonal and
    determinant signs. Every sigma entry is recomputed from the distribution."""

    support_raw = check.get("support")
    if not isinstance(support_raw, list) or not support_raw:
        raise ValueError("support must be a nonempty list of [x, y] points")
    support = [_vec2(point, f"support[{index}]") for index, point in enumerate(support_raw)]
    probs = rat_list(check.get("probs"), "probs")
    require(len(probs) == len(support), "probs must match the support pointwise")
    require(all(p >= 0 for p in probs), "probabilities must be nonnegative")
    require(sum(probs) == 1, f"probabilities sum to {sum(probs)}, not 1")
    mean = _vec2(check.get("mean"), "mean")
    for j in range(2):
        actual = sum(p * point[j] for p, point in zip(probs, support))
        require(mean[j] == actual, f"mean[{j}] = {mean[j]} != recomputed {actual}")
    sigma = _mat2(check.get("sigma"), "sigma")
    for j in range(2):
        for k in range(2):
            moment = sum(p * point[j] * point[k] for p, point in zip(probs, support))
            actual = moment - mean[j] * mean[k]
            require(sigma[j][k] == actual, f"sigma[{j}][{k}] = {sigma[j][k]} != recomputed {actual}")
    require(sigma[0][1] == sigma[1][0], "covariance matrix must be symmetric")
    det = sigma[0][0] * sigma[1][1] - sigma[0][1] * sigma[1][0]
    actual_psd = sigma[0][0] >= 0 and sigma[1][1] >= 0 and det >= 0
    require(
        as_bool(check.get("psd"), "psd") is actual_psd,
        f"psd gate computes {actual_psd}",
    )


def _eig_2x2_rational(check: dict[str, Any]) -> None:
    """Rational spectrum: eigenvalues via trace/determinant identities and
    eigenvectors via exact M*v = lambda*v."""

    m = _mat2(check.get("m"), "m")
    eigs_raw = check.get("eigs")
    if not isinstance(eigs_raw, list) or len(eigs_raw) != 2:
        raise ValueError("eigs must be [lambda1, lambda2]")
    eigs = [rat(item, f"eigs[{index}]") for index, item in enumerate(eigs_raw)]
    trace = m[0][0] + m[1][1]
    det = m[0][0] * m[1][1] - m[0][1] * m[1][0]
    require(eigs[0] + eigs[1] == trace, f"eig sum {eigs[0] + eigs[1]} != trace {trace}")
    require(eigs[0] * eigs[1] == det, f"eig product {eigs[0] * eigs[1]} != det {det}")
    vecs_raw = check.get("vecs")
    if not isinstance(vecs_raw, list) or len(vecs_raw) != 2:
        raise ValueError("vecs must be [v1, v2]")
    for index, vec_raw in enumerate(vecs_raw):
        vec = _vec2(vec_raw, f"vecs[{index}]")
        require(vec != [0, 0], f"vecs[{index}] must be nonzero")
        image = [m[0][0] * vec[0] + m[0][1] * vec[1], m[1][0] * vec[0] + m[1][1] * vec[1]]
        expected = [eigs[index] * vec[0], eigs[index] * vec[1]]
        require(image == expected, f"M*vecs[{index}] = {image} != lambda*v = {expected}")


def _normal_equations_2x2(check: dict[str, Any]) -> None:
    """Least squares for an n x 2 design: A^T A and A^T y are recomputed, the
    solution solves the normal equations, and resid2 = |y - A x|^2 exactly.
    unique iff det(A^T A) != 0."""

    a_raw = check.get("A")
    if not isinstance(a_raw, list) or len(a_raw) < 2:
        raise ValueError("A must be an n x 2 matrix with n >= 2")
    design = [_vec2(row, f"A[{index}]") for index, row in enumerate(a_raw)]
    y_raw = check.get("y")
    if not isinstance(y_raw, list) or len(y_raw) != len(design):
        raise ValueError("y must match A row count")
    y = [rat_or_int(item, f"y[{index}]") for index, item in enumerate(y_raw)]
    ata = _mat2(check.get("AtA"), "AtA")
    aty = _vec2(check.get("Aty"), "Aty")
    for j in range(2):
        for k in range(2):
            actual = sum(row[j] * row[k] for row in design)
            require(ata[j][k] == actual, f"AtA[{j}][{k}] = {ata[j][k]} != recomputed {actual}")
        actual_aty = sum(row[j] * value for row, value in zip(design, y))
        require(aty[j] == actual_aty, f"Aty[{j}] = {aty[j]} != recomputed {actual_aty}")
    det = ata[0][0] * ata[1][1] - ata[0][1] * ata[1][0]
    unique = as_bool(check.get("unique"), "unique")
    require((det != 0) is unique, f"det(AtA) = {det}: uniqueness is {det != 0}")
    if "solution" in check:
        solution = _vec2(check.get("solution"), "solution")
        for j in range(2):
            lhs = ata[j][0] * solution[0] + ata[j][1] * solution[1]
            require(lhs == aty[j], f"normal equation {j} fails: {lhs} != {aty[j]}")
        if "resid2" in check:
            resid2 = rat(check.get("resid2"), "resid2")
            actual = sum(
                (value - (row[0] * solution[0] + row[1] * solution[1])) ** 2
                for row, value in zip(design, y)
            )
            require(resid2 == actual, f"resid2 = {resid2} != recomputed {actual}")
    else:
        require(not unique, "unique solutions must be declared")


def _rayleigh_max(check: dict[str, Any]) -> None:
    """Max Rayleigh quotient of a symmetric matrix = its largest eigenvalue."""

    eigs = rat_list(check.get("eigs"), "eigs")
    require(bool(eigs), "eigs must be nonempty")
    maximum = rat(check.get("max"), "max")
    require(maximum == max(eigs), f"max eigenvalue is {max(eigs)}, payload claims {maximum}")


# ---------------------------------------------------------------------------
# Stage 84 — broad proof capstone
# ---------------------------------------------------------------------------


def _hypothesis_ledger_bind(check: dict[str, Any]) -> None:
    """Theorem-precondition ledger: every precondition must be bound to
    evidence before the conclusion is enabled; rejections must cite exactly
    the unbound preconditions."""

    preconditions_raw = check.get("preconditions")
    if not isinstance(preconditions_raw, list) or not preconditions_raw:
        raise ValueError("preconditions must be a nonempty string list")
    preconditions = [as_str(item, "precondition") for item in preconditions_raw]
    require(len(set(preconditions)) == len(preconditions), "duplicate preconditions")
    bindings_raw = check.get("bindings")
    if not isinstance(bindings_raw, list):
        raise ValueError("bindings must be a list of [precondition, evidence] pairs")
    bound: set[str] = set()
    for index, binding in enumerate(bindings_raw):
        if not isinstance(binding, list) or len(binding) != 2:
            raise ValueError(f"bindings[{index}] must be [precondition, evidence]")
        name = as_str(binding[0], f"bindings[{index}][0]")
        as_str(binding[1], f"bindings[{index}][1]")
        require(name in preconditions, f"binding for unknown precondition {name!r}")
        bound.add(name)
    all_bound = bound == set(preconditions)
    require(
        as_bool(check.get("all_bound"), "all_bound") is all_bound,
        f"all_bound is {all_bound}",
    )
    require(
        as_bool(check.get("conclusion_enabled"), "conclusion_enabled") is all_bound,
        "conclusion is enabled iff every precondition is bound",
    )
    if not all_bound:
        unbound = check.get("unbound")
        expected = sorted(set(preconditions) - bound)
        require(
            unbound == expected,
            f"unbound preconditions must be cited exactly: {expected}",
        )


def _induction_families(check: dict[str, Any], family: str, n: int) -> tuple[Fraction, Fraction]:
    """(exact sum by term loop, closed form) for the statement family."""

    if family == "sum_odd_square":
        return sum(Fraction(2 * k - 1) for k in range(1, n + 1)), Fraction(n * n)
    if family == "sum_first_n":
        return sum(Fraction(k) for k in range(1, n + 1)), Fraction(n * (n + 1), 2)
    if family == "sum_squares":
        return (
            sum(Fraction(k * k) for k in range(1, n + 1)),
            Fraction(n * (n + 1) * (2 * n + 1), 6),
        )
    if family == "geometric_sum":
        ratio = rat(check.get("r"), "r")
        require(ratio != 1, "geometric_sum needs r != 1")
        total = sum((ratio**k for k in range(n + 1)), Fraction(0))
        return total, (ratio ** (n + 1) - 1) / (ratio - 1)
    raise ValueError(f"unsupported induction family {family!r}")


def _induction_certificate(check: dict[str, Any]) -> None:
    """Base + replay window for a closed statement family, with declared
    instance values recomputed (instance-level certificate, not the
    universal theorem — PLAN §2/84 honest-scope note)."""

    family = as_str(check.get("statement_family"), "statement_family")
    base_n = as_int(check.get("base_n"), "base_n")
    replay_to = as_int(check.get("replay_to"), "replay_to")
    require(base_n >= 0, "base_n must be nonnegative")
    require(
        base_n <= replay_to <= base_n + _MAX_INDUCTION_WINDOW,
        f"replay window must be within {_MAX_INDUCTION_WINDOW} of base_n",
    )
    for n in range(base_n, replay_to + 1):
        total, closed = _induction_families(check, family, n)
        require(total == closed, f"identity fails at n={n}: {total} != {closed}")
    instances_raw = check.get("instances")
    if not isinstance(instances_raw, list) or not instances_raw:
        raise ValueError("instances must be a nonempty list of [n, value] pairs")
    for index, instance in enumerate(instances_raw):
        if not isinstance(instance, list) or len(instance) != 2:
            raise ValueError(f"instances[{index}] must be [n, value]")
        n = as_int(instance[0], f"instances[{index}][0]")
        require(base_n <= n <= replay_to, f"instances[{index}] n={n} outside the window")
        declared = rat_or_int(instance[1], f"instances[{index}][1]")
        total, _ = _induction_families(check, family, n)
        require(declared == total, f"instances[{index}] value {declared} != recomputed {total}")


_RESIDUE_EXPRS = {
    "square": lambda r: r * r,
    "cube": lambda r: r**3,
    "fourth_power": lambda r: r**4,
}


def _exhaustive_residue_cases(check: dict[str, Any]) -> None:
    """Complete residue-class case analysis mod m: the case list must be
    exactly 0..m-1 and every value is replayed — this IS a complete proof
    for the modular statement."""

    modulus = as_int(check.get("modulus"), "modulus")
    require(2 <= modulus <= _MAX_MODULUS, f"modulus must be in 2..{_MAX_MODULUS}")
    expr = as_str(check.get("expr"), "expr")
    if expr not in _RESIDUE_EXPRS:
        raise ValueError(f"unsupported residue expr {expr!r}")
    residues = check.get("residues")
    require(
        residues == list(range(modulus)),
        f"residue cases must be exactly 0..{modulus - 1} (completeness)",
    )
    values = check.get("values")
    expected = [_RESIDUE_EXPRS[expr](r) % modulus for r in range(modulus)]
    require(values == expected, f"residue values mismatch: recomputed {expected}")
    target = as_int(check.get("target"), "target")
    require(0 <= target < modulus, "target must be a residue class")
    require(
        as_bool(check.get("target_hit"), "target_hit") is (target in expected),
        f"target {target} hit status is {target in expected}",
    )


def _ext_euclid_witness(check: dict[str, Any]) -> None:
    """Modular inverse with a Bezout certificate: a*inverse = 1 (mod m) and
    bezout_s*a + bezout_t*m = 1, with bezout_s = inverse (mod m)."""

    a = as_int(check.get("a"), "a")
    m = as_int(check.get("m"), "m")
    inverse = as_int(check.get("inverse"), "inverse")
    bezout_s = as_int(check.get("bezout_s"), "bezout_s")
    bezout_t = as_int(check.get("bezout_t"), "bezout_t")
    require(m >= 2, "modulus must be at least 2")
    require(0 <= inverse < m, "inverse must be reduced mod m")
    require((a * inverse) % m == 1, f"a*inverse = {a * inverse} is not 1 mod {m}")
    require(
        bezout_s * a + bezout_t * m == 1,
        f"Bezout identity fails: {bezout_s}*{a} + {bezout_t}*{m} != 1",
    )
    require(bezout_s % m == inverse, "bezout_s must reduce to the inverse mod m")


OPS: dict[str, OpFn] = {
    "cov_matrix_psd": _cov_matrix_psd,
    "eig_2x2_rational": _eig_2x2_rational,
    "normal_equations_2x2": _normal_equations_2x2,
    "rayleigh_max": _rayleigh_max,
    "hypothesis_ledger_bind": _hypothesis_ledger_bind,
    "induction_certificate": _induction_certificate,
    "exhaustive_residue_cases": _exhaustive_residue_cases,
    "ext_euclid_witness": _ext_euclid_witness,
}
