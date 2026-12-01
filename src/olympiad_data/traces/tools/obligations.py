"""Offline verifier obligation and result types for strategy traces."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Mapping


class VerificationStatus(str, Enum):
    """Terminal status for an offline verifier obligation."""

    VERIFIED = "verified"
    REFUTED = "refuted"
    UNKNOWN = "unknown"
    UNAVAILABLE = "unavailable"
    ERROR = "error"


@dataclass(frozen=True, slots=True)
class VerificationObligation:
    """A normalized request for an offline verifier backend."""

    kind: str
    payload: Mapping[str, object]


@dataclass(frozen=True, slots=True)
class VerificationResult:
    """Structured result from an offline verifier backend."""

    status: VerificationStatus
    obligation: VerificationObligation
    message: str
    details: tuple[str, ...] = ()

    @property
    def verified(self) -> bool:
        return self.status is VerificationStatus.VERIFIED


def crt_compatibility(congruences: Iterable[tuple[int, int]]) -> VerificationObligation:
    """Build a CRT compatibility obligation.

    Each congruence is ``(residue, modulus)`` and represents
    ``x == residue (mod modulus)``.
    """

    normalized = tuple((int(residue), int(modulus)) for residue, modulus in congruences)
    return VerificationObligation(
        kind="crt_compatibility",
        payload={"congruences": normalized},
    )


def simple_graph_degree(vertices: int, degree: int) -> VerificationObligation:
    """Build an existence obligation for a simple regular graph."""

    return VerificationObligation(
        kind="simple_graph_degree",
        payload={"vertices": int(vertices), "degree": int(degree)},
    )


def modular_branch_exhaustive(
    modulus: int,
    residues: Iterable[int],
) -> VerificationObligation:
    """Build an obligation that checks whether branches cover all residues."""

    return VerificationObligation(
        kind="modular_branch_exhaustive",
        payload={
            "modulus": int(modulus),
            "residues": tuple(int(residue) for residue in residues),
        },
    )


def finite_function_table_consistency(
    entries: Iterable[tuple[int, int]],
) -> VerificationObligation:
    """Build an obligation that checks a finite table is single-valued."""

    return VerificationObligation(
        kind="finite_function_table_consistency",
        payload={"entries": tuple((int(arg), int(value)) for arg, value in entries)},
    )


def linear_diophantine_gate(
    a: int,
    b: int,
    c: int,
    *,
    witness: tuple[int, int] | None = None,
    claim: str = "solvable",
) -> VerificationObligation:
    """Build an obligation for integer solvability of ``a*x + b*y = c``."""

    if claim not in {"solvable", "unsolvable"}:
        raise ValueError("linear_diophantine_gate claim must be 'solvable' or 'unsolvable'")
    payload: dict[str, object] = {"a": int(a), "b": int(b), "c": int(c), "claim": claim}
    if witness is not None:
        x, y = witness
        payload["witness"] = (int(x), int(y))
    return VerificationObligation(kind="linear_diophantine_gate", payload=payload)


def finite_branch_partition(
    universe: Iterable[int],
    branches: Iterable[Iterable[int]],
    *,
    require_nonempty: bool = True,
) -> VerificationObligation:
    """Build an obligation that checks finite branches are disjoint and exhaustive."""

    return VerificationObligation(
        kind="finite_branch_partition",
        payload={
            "universe": tuple(int(value) for value in universe),
            "branches": tuple(tuple(int(value) for value in branch) for branch in branches),
            "require_nonempty": bool(require_nonempty),
        },
    )


def inequality_equality_case(
    variables: Iterable[str],
    bounds: Mapping[str, tuple[int, int]],
    expression: Mapping[str, object],
    *,
    target: int = 0,
    claim: str = "attainable",
    witness: Mapping[str, int] | None = None,
) -> VerificationObligation:
    """Build a bounded equality-attainment obligation for integer variables.

    ``expression`` is a small arithmetic expression tree using ``op`` values:
    ``var``, ``const``, ``add``, ``sub``, ``mul``, and ``square``.
    """

    if claim not in {"attainable", "unattainable"}:
        raise ValueError("inequality_equality_case claim must be 'attainable' or 'unattainable'")
    payload: dict[str, object] = {
        "variables": tuple(str(variable) for variable in variables),
        "bounds": {
            str(name): (int(lo), int(hi))
            for name, (lo, hi) in bounds.items()
        },
        "expression": dict(expression),
        "target": int(target),
        "claim": claim,
    }
    if witness is not None:
        payload["witness"] = {str(name): int(value) for name, value in witness.items()}
    return VerificationObligation(
        kind="inequality_equality_case",
        payload=payload,
    )


def bounded_counterexample_search(
    variables: Iterable[str],
    bounds: Mapping[str, tuple[int, int]],
    lhs: Mapping[str, object],
    relation: str,
    rhs: Mapping[str, object],
    *,
    assumptions: Iterable[Mapping[str, object]] = (),
) -> VerificationObligation:
    """Build a bounded universal-claim check.

    The backend searches for a counterexample to ``lhs relation rhs`` over the
    finite integer box. ``unsat`` means the bounded claim is verified; ``sat``
    means the claim is refuted by a model.
    """

    return VerificationObligation(
        kind="bounded_counterexample_search",
        payload={
            "variables": tuple(str(variable) for variable in variables),
            "bounds": {
                str(name): (int(lo), int(hi))
                for name, (lo, hi) in bounds.items()
            },
            "lhs": dict(lhs),
            "relation": str(relation),
            "rhs": dict(rhs),
            "assumptions": tuple(dict(assumption) for assumption in assumptions),
        },
    )


def substitution_legality(
    domain: Iterable[int],
    substitutions: Iterable[tuple[int, int]],
    *,
    nonzero_positions: Iterable[int] = (),
) -> VerificationObligation:
    """Build a finite functional-equation substitution legality obligation."""

    return VerificationObligation(
        kind="substitution_legality",
        payload={
            "domain": tuple(int(value) for value in domain),
            "substitutions": tuple((int(left), int(right)) for left, right in substitutions),
            "nonzero_positions": tuple(int(index) for index in nonzero_positions),
        },
    )
