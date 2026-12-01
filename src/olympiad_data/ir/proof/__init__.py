"""The proof IR — the typed source record behind a proof-bearing trace.

The arithmetic IR (:mod:`olympiad_data.ir`) represents what a record COMPUTES.
This package represents what a record CLAIMS, and how each claim is discharged.

Design notes live in ``.agents/notes/archived/ai-notes/08-21-2026/Proof-IR-Design/01-design.md``. The
two rules that shape everything here:

- **D1** the proof IR EMBEDS the arithmetic IR; ``eval:``/``rw:``/``compute:``
  stay ``Relation`` nodes over ``Fraction``. Computation inside a proof is
  already solved and already certified; do not re-solve it.
- **D2** the proposition language is exactly what the discharge backends can
  decide. Quantifiers are bounded. No node exists that nothing can check.
"""

from __future__ import annotations

from olympiad_data.ir.proof.prop import (
    And,
    Compare,
    Congruent,
    Divides,
    Domain,
    Exists,
    FiniteSet,
    Forall,
    Implies,
    IntRange,
    MAX_DOMAIN_SIZE,
    Member,
    Not,
    Or,
    Prop,
    PropEvaluationError,
    PropSyntaxError,
    Residues,
    bound_variables,
    canonicalize_prop,
    domain_values,
    evaluate_prop,
    free_variables,
    parse_prop,
    render_prop,
)

__all__ = [
    "And",
    "Compare",
    "Congruent",
    "Divides",
    "Domain",
    "Exists",
    "FiniteSet",
    "Forall",
    "Implies",
    "IntRange",
    "MAX_DOMAIN_SIZE",
    "Member",
    "Not",
    "Or",
    "Prop",
    "PropEvaluationError",
    "PropSyntaxError",
    "Residues",
    "bound_variables",
    "canonicalize_prop",
    "domain_values",
    "evaluate_prop",
    "free_variables",
    "parse_prop",
    "render_prop",
]
