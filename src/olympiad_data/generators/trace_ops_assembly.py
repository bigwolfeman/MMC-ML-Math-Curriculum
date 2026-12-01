"""Shared registration of proof-assembly trace ops for band C/D assembly lanes.

The core :mod:`olympiad_data.generators.trace_dsl` vocabulary is computation-
shaped (``eval``/``rw``/``gate``/``fact``…). Assembly substages (31.15, 34.12,
35.13, and the band-D rounded-closure assemblies) additionally emit the
lemma-dependency-graph lines that ``certification/oracles/proof_graph.py`` and
``certification.certifier`` recognise as a C3 proof assembly:

    claim: P0 <statement>
    lemma: L_x <statement>
    depends_on: L_x <- {P0}
    verified_by: L_x <- <external_check_id>
    assemble: target <- {L_x}

These are a closed, structured vocabulary — NOT free prose — so the validators
here enforce the exact shapes the proof-graph parser needs (a capitalised node
id, an arrow, braced source ids). A malformed assembly line fails at
``Trace.build()`` instead of silently degrading the C3 dependency graph.

Registration is idempotent and import-time; generators that emit assembly
traces ``import olympiad_data.generators.trace_ops_assembly`` for the side
effect.
"""

from __future__ import annotations

import re

from olympiad_data.generators.trace_dsl import _OPS, register_op

# A node/leaf id: capitalised, may carry digits/underscores (P0, L_prob, F1).
_ID = r"[A-Z][A-Za-z0-9_]*"
_LEADING_ID = re.compile(rf"^{_ID}\b")
# depends_on target must be a capitalised node id (proof_graph._dependency_target
# only recognises those); assemble's target node ("target") may be lowercase and
# only the braced source ids are parsed, so it accepts any leading identifier.
_DEP_EDGE = re.compile(rf"^{_ID}\s*<-\s*\{{[^}}]*\}}\s*$")
_ASM_EDGE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*\s*<-\s*\{[^}]*\}\s*$")
# A verified_by binding is either a bare external/solver check id, or a
# branch_exhaustive certificate (modulus=<m>,residues={<...>}) — both shapes
# are recognised by certification/oracles/proof_graph.py::_parse_leaf_certificate.
_BIND = re.compile(
    rf"^{_ID}\s*<-\s*(?:"
    r"[A-Za-z][A-Za-z0-9_]*"
    r"|branch_exhaustive:modulus=[+-]?\d[\d,]*,residues=\{[^}]*\}"
    r")\s*$"
)


def _needs_leading_id(payload: str) -> str | None:
    if not _LEADING_ID.match(payload):
        return "assembly node must start with a capitalised id (P0, L_prob)"
    return None


def _needs_dep_edge(payload: str) -> str | None:
    if not _DEP_EDGE.match(payload):
        return "depends_on must read '<CapId> <- {<ids>}'"
    return None


def _needs_asm_edge(payload: str) -> str | None:
    if not _ASM_EDGE.match(payload):
        return "assemble must read '<target> <- {<ids>}'"
    return None


def _needs_binding(payload: str) -> str | None:
    if not _BIND.match(payload):
        return "verified_by must read '<LeafId> <- <external_check_id>'"
    return None


_ASSEMBLY_OPS = {
    "claim": _needs_leading_id,
    "lemma": _needs_leading_id,
    "prove_leaf": _needs_leading_id,
    "depends_on": _needs_dep_edge,
    "assemble": _needs_asm_edge,
    "verified_by": _needs_binding,
}


def append_two_leaf(trace, l1_id, l1_stmt, l2_id, l2_stmt, check1, check2, answer):
    """Append the canonical honest-C3 two-leaf assembly tail to a trace that
    already has given/goal/route lines, then build().

    Produces two independent lemma leaves, a dependency edge, one verified_by
    binding per leaf (to distinct oracle check ids ``check1``/``check2`` that the
    oracle must emit as verified), an assemble step citing both, and a qed. The
    honest-C3 policy requires >=2 independently-recomputed leaves + a valid DAG;
    this is the minimal shape that satisfies it (11 lines, so callers pass
    ``Trace(question, max_lines=11)``).
    """
    return (
        trace.atom("lemma", f"{l1_id} {l1_stmt}")
        .atom("lemma", f"{l2_id} {l2_stmt}")
        .atom("depends_on", f"{l2_id} <- {{{l1_id}}}")
        .atom("verified_by", f"{l1_id} <- {check1}")
        .atom("verified_by", f"{l2_id} <- {check2}")
        .atom("assemble", f"target <- {{{l1_id},{l2_id}}}")
        .qed(f"assembled {l1_id},{l2_id}")
        .answer(answer)
        .build()
    )


def register_assembly_ops() -> None:
    """Register (idempotently) the proof-assembly ops with real validators."""
    for name, validator in _ASSEMBLY_OPS.items():
        # register_op overwrites; re-registering with the same validator is a
        # no-op in effect, so calling this multiple times is safe.
        if _OPS.get(name) is not validator:
            register_op(name, validator)


register_assembly_ops()
