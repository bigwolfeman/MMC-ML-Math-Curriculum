"""Lazy Z3 backend for offline strategy-trace verifier obligations."""

from __future__ import annotations

import importlib
import math
from types import ModuleType
from typing import Callable, TypeAlias

from olympiad_data.traces.tools.obligations import (
    VerificationObligation,
    VerificationResult,
    VerificationStatus,
)


_Backend: TypeAlias = Callable[[ModuleType, VerificationObligation, int], VerificationResult]
_MAX_EXPLICIT_GRAPH_VERTICES = 8
_MAX_BOUNDED_DOMAIN_SIZE = 10_000


def verify_obligation(
    obligation: VerificationObligation,
    *,
    timeout_ms: int = 1000,
) -> VerificationResult:
    """Verify one obligation with Z3.

    Z3 is imported lazily so generation and training code can import this
    package without making the solver a runtime dependency. If Z3 is absent,
    the result is explicitly ``unavailable`` and never ``verified``.
    """

    try:
        z3 = _load_z3()
    except ImportError as exc:
        return VerificationResult(
            status=VerificationStatus.UNAVAILABLE,
            obligation=obligation,
            message=f"z3 backend unavailable: {exc}",
        )

    backend = _BACKENDS.get(obligation.kind)
    if backend is None:
        return VerificationResult(
            status=VerificationStatus.ERROR,
            obligation=obligation,
            message=f"unsupported obligation kind {obligation.kind!r}",
        )

    try:
        return backend(z3, obligation, timeout_ms)
    except (TypeError, ValueError) as exc:
        return VerificationResult(
            status=VerificationStatus.ERROR,
            obligation=obligation,
            message=str(exc),
        )
    except Exception as exc:
        return VerificationResult(
            status=VerificationStatus.ERROR,
            obligation=obligation,
            message=f"z3 backend error: {type(exc).__name__}: {exc}",
        )


def _load_z3() -> ModuleType:
    return importlib.import_module("z3")


def _verify_crt_compatibility(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    congruences = _tuple_pairs(obligation, "congruences")
    if not congruences:
        raise ValueError("crt_compatibility requires at least one congruence")
    for _, modulus in congruences:
        if modulus <= 0:
            raise ValueError("crt_compatibility requires positive moduli")

    solver = _solver(z3, timeout_ms)
    x = z3.Int("x")
    for residue, modulus in congruences:
        solver.add(x % modulus == residue % modulus)

    return _sat_refutes_nothing(
        z3,
        solver,
        obligation,
        verified_message="CRT congruences are jointly satisfiable",
        refuted_message="CRT congruences are inconsistent",
    )


def _verify_simple_graph_degree(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    vertices = _int_payload(obligation, "vertices")
    degree = _int_payload(obligation, "degree")
    if vertices < 0:
        raise ValueError("simple_graph_degree requires vertices >= 0")
    if degree < 0:
        raise ValueError("simple_graph_degree requires degree >= 0")
    if degree > max(0, vertices - 1):
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message="simple regular graph degree exceeds vertices-1",
        )
    if vertices * degree % 2:
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message="simple regular graph has odd incidence count",
        )
    if vertices > _MAX_EXPLICIT_GRAPH_VERTICES:
        return VerificationResult(
            status=VerificationStatus.VERIFIED,
            obligation=obligation,
            message=(
                "simple regular graph degree constraints pass theorem gate "
                "outside explicit Z3 graph bound"
            ),
        )

    solver = _solver(z3, timeout_ms)
    edges = {
        (i, j): z3.Bool(f"edge_{i}_{j}")
        for i in range(vertices)
        for j in range(i + 1, vertices)
    }
    for vertex in range(vertices):
        degree_terms = []
        for other in range(vertices):
            if other == vertex:
                continue
            edge = edges[(min(vertex, other), max(vertex, other))]
            degree_terms.append(z3.If(edge, 1, 0))
        solver.add(_sum_ints(z3, degree_terms) == degree)

    return _sat_refutes_nothing(
        z3,
        solver,
        obligation,
        verified_message="simple regular graph degree constraints are satisfiable",
        refuted_message="simple regular graph degree constraints are impossible",
    )


def _verify_modular_branch_exhaustive(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    modulus = _int_payload(obligation, "modulus")
    if modulus <= 0:
        raise ValueError("modular_branch_exhaustive requires a positive modulus")
    residues = tuple(
        sorted({int(residue) % modulus for residue in _tuple_payload(obligation, "residues")})
    )

    solver = _solver(z3, timeout_ms)
    x = z3.Int("residue")
    solver.add(x >= 0, x < modulus)
    for residue in residues:
        solver.add(x != residue)

    checked = solver.check()
    if checked == z3.unsat:
        return VerificationResult(
            status=VerificationStatus.VERIFIED,
            obligation=obligation,
            message="modular branches cover every residue class",
        )
    if checked == z3.sat:
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message="modular branches leave at least one residue class uncovered",
        )
    return _unknown_result(solver, obligation)


def _verify_finite_function_table_consistency(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    entries = _tuple_pairs(obligation, "entries")
    assigned: dict[int, int] = {}
    for arg, value in entries:
        previous = assigned.get(arg)
        if previous is not None and previous != value:
            return VerificationResult(
                status=VerificationStatus.REFUTED,
                obligation=obligation,
                message=f"finite function table assigns both {previous} and {value} to {arg}",
            )
        assigned[arg] = value

    solver = _solver(z3, timeout_ms)
    function = z3.Function("finite_table", z3.IntSort(), z3.IntSort())
    for arg, value in entries:
        solver.add(function(arg) == value)

    return _sat_refutes_nothing(
        z3,
        solver,
        obligation,
        verified_message="finite function table is single-valued",
        refuted_message="finite function table assigns conflicting values",
    )


def _verify_linear_diophantine_gate(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    a = _int_payload(obligation, "a")
    b = _int_payload(obligation, "b")
    c = _int_payload(obligation, "c")
    claim = _str_payload(obligation, "claim")
    if claim not in {"solvable", "unsolvable"}:
        raise ValueError("linear_diophantine_gate claim must be solvable or unsolvable")
    witness = obligation.payload.get("witness")
    if witness is not None:
        if not isinstance(witness, tuple) or len(witness) != 2:
            raise TypeError("linear_diophantine_gate.witness must be a pair")
        x_w, y_w = witness
        if not isinstance(x_w, int) or not isinstance(y_w, int):
            raise TypeError("linear_diophantine_gate.witness must contain ints")
        if a * x_w + b * y_w != c:
            return VerificationResult(
                status=VerificationStatus.REFUTED,
                obligation=obligation,
                message="linear Diophantine witness does not satisfy equation",
            )

    solvable = c == 0 if a == 0 and b == 0 else c % math.gcd(abs(a), abs(b)) == 0
    if (claim == "solvable") == solvable:
        return VerificationResult(
            status=VerificationStatus.VERIFIED,
            obligation=obligation,
            message=f"linear Diophantine {claim} claim matches gcd gate",
        )
    return VerificationResult(
        status=VerificationStatus.REFUTED,
        obligation=obligation,
        message="linear Diophantine claim contradicts gcd gate",
    )


def _verify_finite_branch_partition(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    universe = tuple(_int_tuple_payload(obligation, "universe"))
    branches_raw = _tuple_payload(obligation, "branches")
    require_nonempty = _bool_payload(obligation, "require_nonempty")
    branches: list[tuple[int, ...]] = []
    for index, branch in enumerate(branches_raw):
        if not isinstance(branch, tuple):
            raise TypeError(f"finite_branch_partition.branches[{index}] must be a tuple")
        if not all(isinstance(value, int) for value in branch):
            raise TypeError(f"finite_branch_partition.branches[{index}] must contain ints")
        branches.append(tuple(branch))

    universe_set = set(universe)
    if len(universe_set) != len(universe):
        raise ValueError("finite_branch_partition universe has duplicate elements")

    seen: set[int] = set()
    for index, branch in enumerate(branches):
        if require_nonempty and not branch:
            return VerificationResult(
                status=VerificationStatus.REFUTED,
                obligation=obligation,
                message=f"finite branch {index} is empty",
            )
        branch_set = set(branch)
        if len(branch_set) != len(branch):
            return VerificationResult(
                status=VerificationStatus.REFUTED,
                obligation=obligation,
                message=f"finite branch {index} contains duplicate elements",
            )
        outside = sorted(branch_set - universe_set)
        if outside:
            return VerificationResult(
                status=VerificationStatus.REFUTED,
                obligation=obligation,
                message=f"finite branch {index} leaves universe: {outside}",
            )
        overlap = sorted(seen & branch_set)
        if overlap:
            return VerificationResult(
                status=VerificationStatus.REFUTED,
                obligation=obligation,
                message=f"finite branches overlap on {overlap}",
            )
        seen.update(branch_set)

    missing = sorted(universe_set - seen)
    if missing:
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message=f"finite branches miss universe elements {missing}",
        )

    solver = _solver(z3, timeout_ms)
    x = z3.Int("branch_member")
    solver.add(z3.Or(*(x == value for value in universe)) if universe else z3.BoolVal(False))
    for value in seen:
        solver.add(x != value)
    checked = solver.check()
    if checked == z3.unsat:
        return VerificationResult(
            status=VerificationStatus.VERIFIED,
            obligation=obligation,
            message="finite branches are disjoint and exhaustive",
        )
    if checked == z3.sat:
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message="finite branches leave an uncovered value",
        )
    return _unknown_result(solver, obligation)


def _verify_inequality_equality_case(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    variables, z3_vars, solver = _bounded_integer_box(z3, obligation, timeout_ms)
    expr = _z3_expr(z3, obligation.payload["expression"], z3_vars)
    target = _int_payload(obligation, "target")
    claim = _str_payload(obligation, "claim")
    if claim not in {"attainable", "unattainable"}:
        raise ValueError("inequality_equality_case claim must be attainable or unattainable")
    witness = obligation.payload.get("witness")
    if witness is not None:
        if not isinstance(witness, dict):
            raise TypeError("inequality_equality_case.witness must be a dict")
        witness_solver = _solver(z3, timeout_ms)
        witness_vars = {name: z3.Int(name) for name in variables}
        bounds = obligation.payload["bounds"]
        for name in variables:
            if name not in witness or not isinstance(witness[name], int):
                raise TypeError(f"inequality_equality_case.witness missing int for {name!r}")
            lo, hi = bounds[name]
            witness_solver.add(witness_vars[name] == witness[name])
            witness_solver.add(witness_vars[name] >= lo, witness_vars[name] <= hi)
        witness_expr = _z3_expr(z3, obligation.payload["expression"], witness_vars)
        witness_solver.add(witness_expr == target)
        if witness_solver.check() != z3.sat:
            return VerificationResult(
                status=VerificationStatus.REFUTED,
                obligation=obligation,
                message="equality witness does not attain the target",
            )
    solver.add(expr == target)
    checked = solver.check()
    if checked == z3.sat and claim == "attainable":
        model = solver.model()
        witness = ", ".join(f"{name}={model[z3_vars[name]]}" for name in variables)
        return VerificationResult(
            status=VerificationStatus.VERIFIED,
            obligation=obligation,
            message="equality case is attained in the bounded domain",
            details=(witness,),
        )
    if checked == z3.unsat and claim == "unattainable":
        return VerificationResult(
            status=VerificationStatus.VERIFIED,
            obligation=obligation,
            message="equality case is unattainable in the bounded domain",
        )
    if checked == z3.sat or checked == z3.unsat:
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message="equality case claim contradicts bounded domain search",
        )
    return _unknown_result(solver, obligation)


def _verify_bounded_counterexample_search(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    variables, z3_vars, solver = _bounded_integer_box(z3, obligation, timeout_ms)
    lhs = _z3_expr(z3, obligation.payload["lhs"], z3_vars)
    rhs = _z3_expr(z3, obligation.payload["rhs"], z3_vars)
    assumptions = _tuple_payload(obligation, "assumptions")
    for index, assumption in enumerate(assumptions):
        if not isinstance(assumption, dict):
            raise TypeError(f"bounded_counterexample_search.assumptions[{index}] must be a dict")
        solver.add(_z3_atom(z3, assumption, z3_vars))
    relation = obligation.payload["relation"]
    if not isinstance(relation, str):
        raise TypeError("bounded_counterexample_search.relation must be a string")
    claim = _z3_relation(z3, lhs, relation, rhs)
    solver.add(z3.Not(claim))
    checked = solver.check()
    if checked == z3.unsat:
        return VerificationResult(
            status=VerificationStatus.VERIFIED,
            obligation=obligation,
            message="bounded universal claim has no counterexample",
        )
    if checked == z3.sat:
        model = solver.model()
        witness = ", ".join(f"{name}={model[z3_vars[name]]}" for name in variables)
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message="bounded universal claim has a counterexample",
            details=(witness,),
        )
    return _unknown_result(solver, obligation)


def _verify_substitution_legality(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
) -> VerificationResult:
    domain = tuple(_int_tuple_payload(obligation, "domain"))
    substitutions = _tuple_pairs(obligation, "substitutions")
    nonzero_positions = tuple(_int_tuple_payload(obligation, "nonzero_positions"))
    if len(set(domain)) != len(domain):
        raise ValueError("substitution_legality domain has duplicate elements")
    if not domain:
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message="substitution domain is empty",
        )
    for index in nonzero_positions:
        if index < 0 or index > 1:
            raise ValueError("substitution nonzero positions must be 0 or 1")
    domain_set = set(domain)
    for sub_index, pair in enumerate(substitutions):
        if pair[0] not in domain_set or pair[1] not in domain_set:
            return VerificationResult(
                status=VerificationStatus.REFUTED,
                obligation=obligation,
                message=f"substitution {sub_index} leaves the declared domain",
            )
        for position in nonzero_positions:
            if pair[position] == 0:
                return VerificationResult(
                    status=VerificationStatus.REFUTED,
                    obligation=obligation,
                    message=f"substitution {sub_index} violates nonzero position {position}",
                )

    solver = _solver(z3, timeout_ms)
    domain_terms = [z3.IntVal(value) for value in domain]
    for sub_index, (left, right) in enumerate(substitutions):
        x = z3.Int(f"sub_{sub_index}_x")
        y = z3.Int(f"sub_{sub_index}_y")
        solver.add(x == left, y == right)
        solver.add(z3.Or(*(x == value for value in domain_terms)))
        solver.add(z3.Or(*(y == value for value in domain_terms)))
        for position in nonzero_positions:
            solver.add((x if position == 0 else y) != 0)

    return _sat_refutes_nothing(
        z3,
        solver,
        obligation,
        verified_message="all substitutions are legal in the finite domain",
        refuted_message="a substitution legality constraint is unsatisfiable",
    )


def _solver(z3: ModuleType, timeout_ms: int):
    if timeout_ms < 0:
        raise ValueError("timeout_ms must be >= 0")
    solver = z3.Solver()
    if timeout_ms:
        solver.set("timeout", timeout_ms)
    return solver


def _sat_refutes_nothing(
    z3: ModuleType,
    solver,
    obligation: VerificationObligation,
    *,
    verified_message: str,
    refuted_message: str,
) -> VerificationResult:
    checked = solver.check()
    if checked == z3.sat:
        return VerificationResult(
            status=VerificationStatus.VERIFIED,
            obligation=obligation,
            message=verified_message,
        )
    if checked == z3.unsat:
        return VerificationResult(
            status=VerificationStatus.REFUTED,
            obligation=obligation,
            message=refuted_message,
        )
    return _unknown_result(solver, obligation)


def _unknown_result(solver, obligation: VerificationObligation) -> VerificationResult:
    reason = str(solver.reason_unknown())
    details = (reason,) if reason else ()
    return VerificationResult(
        status=VerificationStatus.UNKNOWN,
        obligation=obligation,
        message="z3 returned unknown",
        details=details,
    )


def _int_payload(obligation: VerificationObligation, key: str) -> int:
    value = obligation.payload[key]
    if not isinstance(value, int):
        raise TypeError(f"{obligation.kind}.{key} must be an int")
    return value


def _tuple_payload(obligation: VerificationObligation, key: str) -> tuple[object, ...]:
    value = obligation.payload[key]
    if not isinstance(value, tuple):
        raise TypeError(f"{obligation.kind}.{key} must be a tuple")
    return value


def _tuple_pairs(obligation: VerificationObligation, key: str) -> tuple[tuple[int, int], ...]:
    values = _tuple_payload(obligation, key)
    pairs: list[tuple[int, int]] = []
    for index, value in enumerate(values):
        if not isinstance(value, tuple) or len(value) != 2:
            raise TypeError(f"{obligation.kind}.{key}[{index}] must be a pair")
        left, right = value
        if not isinstance(left, int) or not isinstance(right, int):
            raise TypeError(f"{obligation.kind}.{key}[{index}] must contain ints")
        pairs.append((left, right))
    return tuple(pairs)


def _sum_ints(z3: ModuleType, values: list[object]):
    total = z3.IntVal(0)
    for value in values:
        total += value
    return total


def _str_payload(obligation: VerificationObligation, key: str) -> str:
    value = obligation.payload[key]
    if not isinstance(value, str):
        raise TypeError(f"{obligation.kind}.{key} must be a string")
    return value


def _bool_payload(obligation: VerificationObligation, key: str) -> bool:
    value = obligation.payload[key]
    if not isinstance(value, bool):
        raise TypeError(f"{obligation.kind}.{key} must be a bool")
    return value


def _int_tuple_payload(obligation: VerificationObligation, key: str) -> tuple[int, ...]:
    values = _tuple_payload(obligation, key)
    if not all(isinstance(value, int) for value in values):
        raise TypeError(f"{obligation.kind}.{key} must contain ints")
    return tuple(values)


def _bounded_integer_box(
    z3: ModuleType,
    obligation: VerificationObligation,
    timeout_ms: int,
):
    variables = _tuple_payload(obligation, "variables")
    if not variables or not all(isinstance(variable, str) for variable in variables):
        raise TypeError(f"{obligation.kind}.variables must be a nonempty tuple of strings")
    bounds = obligation.payload["bounds"]
    if not isinstance(bounds, dict):
        raise TypeError(f"{obligation.kind}.bounds must be a dict")

    domain_size = 1
    solver = _solver(z3, timeout_ms)
    z3_vars = {name: z3.Int(name) for name in variables}
    for name in variables:
        bound = bounds.get(name)
        if not isinstance(bound, tuple) or len(bound) != 2:
            raise TypeError(f"{obligation.kind}.bounds[{name!r}] must be a pair")
        lo, hi = bound
        if not isinstance(lo, int) or not isinstance(hi, int):
            raise TypeError(f"{obligation.kind}.bounds[{name!r}] must contain ints")
        if lo > hi:
            raise ValueError(f"{obligation.kind}.bounds[{name!r}] has lo > hi")
        domain_size *= hi - lo + 1
        if domain_size > _MAX_BOUNDED_DOMAIN_SIZE:
            raise ValueError(f"{obligation.kind} bounded domain is too large")
        solver.add(z3_vars[name] >= lo, z3_vars[name] <= hi)
    return tuple(variables), z3_vars, solver


def _z3_expr(z3: ModuleType, expr: object, variables: dict[str, object]):
    if isinstance(expr, int):
        return z3.IntVal(expr)
    if not isinstance(expr, dict):
        raise TypeError("z3 expression must be an int or dict")
    op = expr.get("op")
    if op == "const":
        value = expr.get("value")
        if not isinstance(value, int):
            raise TypeError("const expression value must be an int")
        return z3.IntVal(value)
    if op == "var":
        name = expr.get("name")
        if not isinstance(name, str) or name not in variables:
            raise ValueError(f"unknown variable {name!r}")
        return variables[name]
    if op in {"add", "mul"}:
        args = expr.get("args")
        if not isinstance(args, tuple) or not args:
            raise TypeError(f"{op} expression args must be a nonempty tuple")
        values = [_z3_expr(z3, arg, variables) for arg in args]
        if op == "add":
            total = z3.IntVal(0)
            for value in values:
                total += value
            return total
        product = z3.IntVal(1)
        for value in values:
            product *= value
        return product
    if op == "scale":
        factor = expr.get("factor")
        if not isinstance(factor, int):
            raise TypeError("scale expression factor must be an int")
        return factor * _z3_expr(z3, expr.get("value"), variables)
    if op == "sub":
        left = _z3_expr(z3, expr.get("left"), variables)
        right = _z3_expr(z3, expr.get("right"), variables)
        return left - right
    if op == "square":
        value = _z3_expr(z3, expr.get("value"), variables)
        return value * value
    raise ValueError(f"unsupported z3 expression op {op!r}")


def _z3_atom(z3: ModuleType, atom: dict[str, object], variables: dict[str, object]):
    lhs = _z3_expr(z3, atom.get("lhs"), variables)
    relation = atom.get("relation")
    rhs = _z3_expr(z3, atom.get("rhs"), variables)
    if not isinstance(relation, str):
        raise TypeError("atom relation must be a string")
    return _z3_relation(z3, lhs, relation, rhs)


def _z3_relation(z3: ModuleType, lhs, relation: str, rhs):
    if relation == "==":
        return lhs == rhs
    if relation == "!=":
        return lhs != rhs
    if relation == "<=":
        return lhs <= rhs
    if relation == "<":
        return lhs < rhs
    if relation == ">=":
        return lhs >= rhs
    if relation == ">":
        return lhs > rhs
    raise ValueError(f"unsupported bounded relation {relation!r}")


_BACKENDS: dict[str, _Backend] = {
    "crt_compatibility": _verify_crt_compatibility,
    "simple_graph_degree": _verify_simple_graph_degree,
    "modular_branch_exhaustive": _verify_modular_branch_exhaustive,
    "finite_function_table_consistency": _verify_finite_function_table_consistency,
    "linear_diophantine_gate": _verify_linear_diophantine_gate,
    "finite_branch_partition": _verify_finite_branch_partition,
    "inequality_equality_case": _verify_inequality_equality_case,
    "bounded_counterexample_search": _verify_bounded_counterexample_search,
    "substitution_legality": _verify_substitution_legality,
}
