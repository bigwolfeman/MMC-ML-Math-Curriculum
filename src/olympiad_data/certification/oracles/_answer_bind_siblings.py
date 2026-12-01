"""Answer binders for the 71-84 sibling stages.

A question-only sibling's answer is ``spec.ask(checks, old).answer`` where
``old`` is the PARENT stage's answer. Here ``old`` comes from the parent's own
binder in ``_answer_bind`` (an independent recompute from the checks), never
from the generator, so a generator whose builder writes a wrong answer is
refuted exactly as the parent stage would be. The sibling part of the chain is
a change of notation and label (``N=53`` -> ``53``), plus, for 71.17, the value
the corrected question asks for (``|r|-1``), computed from the check inputs.

A NEW-instance sibling has no parent binder: its ``ask`` computes the answer
from the check's input fields, and the check itself is recomputed by
``_ops_siblings``.

When the parent has no binder, the sibling is left unbound (``None``), the same
honest lower-assurance state as its parent. The parent is resolved per call, so
the result does not depend on which binder module Python imported first.
"""
from __future__ import annotations

from typing import Callable, Optional

from olympiad_data.certification.oracles._answer_bind import _BINDERS, _Skip, register_binders
from olympiad_data.generators.verified_goal_siblings_base import Sibling, load_specs

# The spec modules are pure (no generator registry, no certification import).
SIBLINGS = load_specs()


def _binder(spec: Sibling) -> Optional[Callable[[list[dict]], str]]:
    if spec.build is not None:
        return lambda checks: spec.ask(checks, None).answer
    if spec.beside_of is None:
        return None
    parent_stage = str(spec.beside_of)

    # The parent binder is looked up per call, never at import. The cluster
    # modules (_answer_bind_c73 .. _c81_84) register their binders at the
    # bottom of their own import, and `_answer_bind` imports this module at
    # its bottom. So when a cluster module is imported FIRST (as
    # test_hypothesis_ledger_tables does with _c81_84), this module runs while
    # that cluster is half initialised; an import-time `_BINDERS.get` then
    # found no parent and left every sibling of that cluster unbound for the
    # life of the process (33 of 121 for _c81_84, 31 for _c77_80).
    def bind(checks: list[dict]) -> str:
        parent = _BINDERS.get(parent_stage)
        if parent is None:
            raise _Skip(f"parent {parent_stage} has no binder")
        return spec.ask(checks, parent(checks)).answer

    return bind


register_binders({
    stage: fn
    for stage, spec in SIBLINGS.items()
    if (fn := _binder(spec)) is not None
})
