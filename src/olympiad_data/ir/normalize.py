"""Bring a certified IRRecord into compliance with the trace contract.

`generators/CLAUDE.md` states the rule this module enforces:

    Scratchpads must contain **only mathematical notation**. **No English
    words, abbreviations, or natural language of any kind.** Every token must
    be signal.

    Every step must show **exactly one transformation**. If a human would need
    to do mental math to verify the step, it's a magic jump.

A record lifted from GSM8K violates both. Measured over the 3,032-record base
pool before this module existed:

* **2,530 distinct English fact names** across 9,613 facts (``friends``,
  ``stamps``, ``pages``, and — because the converter picks a nearby word —
  ``from`` 56 times and ``with`` 21 times). Each is a *language* token the
  model must predict inside the trace, carrying no mathematical information:
  the answer is identical whichever noun the converter happened to grab.
* **13.0% of arithmetic lines do more than one operation** (1,252 of 9,598),
  because one relation may hold a whole subexpression: ``99 − 49.5 − 11 =
  38.5`` is two subtractions on one line.

Both are fixed on the RECORD, not in the renderer. `ir/render.py` has one
canonical rendering shared with the MORPH transition shards, and a second
rendering path would be exactly the drift this project keeps paying for. A
normalized record renders through the same `render_trace`, re-executes through
the same executor, and re-certifies through the same `certify_ir`.

Two further properties fall out, both wanted:

* **Fact order becomes question order.** Facts arrive in converter order, which
  is unrelated to the prose (a sampled record ordered its spans 22, 106, 144,
  41, 65). Sorting by span start makes the ``given:`` block a left-to-right
  reading of the question, so its order is determined by the question rather
  than being free target noise.
* **Relation targets are renumbered** ``r0..rN`` in execution order, so the
  split does not leave gaps or a jumbled sequence.

What this module deliberately does NOT do is add a ``check:`` line. The trace
contract wants one, and `verify_strategy_trace` requires one, but a linear
arithmetic chain offers no independent recomputation to check against: the only
available line would restate the last compute step. That is precisely the
ceremony the audit ledger flags (band 21 has no independent verification in any
of its 300 ``check:`` lines). The real verification for this band lives in
`certify_ir`'s perturbation check, which is a generator-side gate rather than a
trace line.
"""

from __future__ import annotations

import re
from dataclasses import replace
from fractions import Fraction
from typing import Dict, List, Tuple

from olympiad_data.ir.expr import (
    BinOp,
    Call,
    Expr,
    Neg,
    Num,
    Var,
    literal_uses,
    literal_values,
    parse_expression,
    render_expression,
)
from olympiad_data.ir.schema import Fact, IRRecord, ProvenanceKind, Relation

__all__ = [
    "canonical_fact_names",
    "derivation_defect",
    "normalize_for_curriculum",
    "split_compound_relations",
]


def _symbol(index: int) -> str:
    """a, b, ... z, a1, b1, ... — identifiers the expression parser accepts."""

    letter = chr(ord("a") + index % 26)
    cycle = index // 26
    return letter if cycle == 0 else f"{letter}{cycle}"


def _rename(node: Expr, mapping: Dict[str, str]) -> Expr:
    """Rewrite variable references over the parsed tree.

    Deliberately not a string replace: a fact named ``a`` is a substring of
    half the identifiers in any expression.
    """

    if isinstance(node, Num):
        return node
    if isinstance(node, Var):
        return Var(mapping.get(node.name, node.name))
    if isinstance(node, Neg):
        return Neg(_rename(node.operand, mapping))
    if isinstance(node, BinOp):
        return BinOp(node.op, _rename(node.left, mapping), _rename(node.right, mapping))
    if isinstance(node, Call):
        return Call(node.func, tuple(_rename(arg, mapping) for arg in node.args))
    raise TypeError(f"unhandled expression node {type(node).__name__}")


def canonical_fact_names(record: IRRecord) -> IRRecord:
    """English fact names -> a, b, c... in order of first mention in the question.

    Facts grounded in a question span sort by that span; anything else (world
    constants, unit conversions) keeps converter order behind them, so the
    result is a total order fixed by the question.
    """

    def sort_key(item: Tuple[int, Fact]) -> Tuple[int, int, int]:
        index, fact = item
        provenance = fact.provenance
        if provenance is not None and provenance.kind in {
            ProvenanceKind.QUESTION_SPAN,
            ProvenanceKind.LEXICAL_CONSTANT,
        }:
            return (0, provenance.start, index)
        return (1, 0, index)

    ordered = [fact for _, fact in sorted(enumerate(record.facts), key=sort_key)]
    mapping = {fact.name: _symbol(i) for i, fact in enumerate(ordered)}
    if any(target in mapping for target in (r.target for r in record.relations)):
        raise ValueError(
            f"{record.problem_id}: a relation target collides with a canonical "
            "fact symbol; renaming would capture it"
        )

    facts = tuple(
        replace(fact, name=mapping[fact.name], entity=None, attribute=None)
        for fact in ordered
    )
    relations = tuple(
        replace(
            relation,
            expression=render_expression(
                _rename(parse_expression(relation.expression), mapping)
            ),
        )
        for relation in record.relations
    )
    return _rebuilt(record, facts, relations, record.query)


def split_compound_relations(record: IRRecord) -> IRRecord:
    """One binary operation per relation, so every compute line is one step.

    Hoists each compound operand into its own relation, post-order, so the
    result is already defined-before-use. Literal provenance follows its
    subtree: `literal_uses` is a left-to-right in-order walk, so a subtree's
    bindings are a contiguous slice of its parent's, and a leaf's operator role
    is set by its immediate parent -- neither of which hoisting changes.

    **The split is value-aware, and has to be.** Splitting
    ``45 ÷ 55 × 440 = 360`` naively produces ``45 ÷ 55 = 9/11`` followed by
    ``9 ÷ 11 × 440 = 360`` -- the renderer must re-expand a non-terminating
    fraction as explicit division to keep round-trip stability, so the "split"
    hands back a two-operator line AND an extra one. A subexpression is only
    hoisted when its exact value is an integer or a terminating decimal;
    otherwise the original single line is strictly better and is kept.
    """

    from olympiad_data.ir.expr import evaluate
    from olympiad_data.ir.values import has_terminating_decimal

    env: Dict[str, Fraction] = {fact.name: fact.value for fact in record.facts}
    relations: List[Relation] = []
    counter = [0]

    def renderable(node: Expr) -> bool:
        """Whether hoisting this subtree yields a clean intermediate value."""

        try:
            return has_terminating_decimal(evaluate(node, env))
        except Exception:  # noqa: BLE001 - an unevaluable subtree is not hoisted
            return False

    def fresh() -> str:
        name = f"t{counter[0]}"
        counter[0] += 1
        return name

    def leaf_count(node: Expr) -> int:
        return len(literal_uses(node))

    def is_leaf(node: Expr) -> bool:
        return isinstance(node, (Num, Var)) or (
            isinstance(node, Neg) and isinstance(node.operand, Num)
        )

    # Each lowering step returns (node, consumed, kept): `consumed` counts the
    # ORIGINAL leaves under this subtree so sibling offsets stay aligned, and
    # `kept` is the subset of bindings still present in the returned node.
    # They differ exactly where a subtree was hoisted -- its bindings moved to
    # the new relation, so the caller must not claim them too. Conflating the
    # two is what made 107 records fail schema construction with "literal
    # provenance values do not match expression leaves".

    def hoist(node: Expr, kept: Tuple) -> Expr:
        """Give `node` its own relation and return a reference to it."""

        target = fresh()
        relations.append(
            Relation(
                target=target,
                expression=render_expression(node),
                literal_provenance=kept,
            )
        )
        env[target] = evaluate(node, env)
        return Var(target)

    def emit(node: Expr, bindings: Tuple, offset: int) -> Tuple[Expr, int, Tuple]:
        """Lower a tree so every remaining operator node has only leaf operands."""

        if is_leaf(node):
            used = leaf_count(node)
            return node, used, bindings[offset : offset + used]

        if isinstance(node, Neg):
            inner, used, kept = _as_operand(node.operand, bindings, offset)
            return Neg(inner), used, kept

        if isinstance(node, BinOp):
            left, used_left, kept_left = _as_operand(node.left, bindings, offset)
            right, used_right, kept_right = _as_operand(
                node.right, bindings, offset + used_left
            )
            return (
                BinOp(node.op, left, right),
                used_left + used_right,
                kept_left + kept_right,
            )

        if isinstance(node, Call):
            args: List[Expr] = []
            used = 0
            kept: Tuple = ()
            for arg in node.args:
                lowered, consumed, arg_kept = _as_operand(
                    arg, bindings, offset + used
                )
                args.append(lowered)
                used += consumed
                kept += arg_kept
            return Call(node.func, tuple(args)), used, kept

        raise TypeError(f"unhandled expression node {type(node).__name__}")

    def _as_operand(
        node: Expr, bindings: Tuple, offset: int
    ) -> Tuple[Expr, int, Tuple]:
        """An operand should be a leaf -- but only split where it pays.

        If the subtree's value is not exactly representable (9/11), hoisting it
        forces the renderer to re-expand it as division on the next line, which
        adds a line AND leaves a two-operator one. Keep it inline instead.
        """

        used = leaf_count(node)
        if is_leaf(node):
            return node, used, bindings[offset : offset + used]
        if not renderable(node):
            return node, used, bindings[offset : offset + used]
        lowered, _, kept = emit(node, bindings, offset)
        if isinstance(lowered, Var):
            return lowered, used, ()
        return hoist(lowered, kept), used, ()

    query = record.query
    for relation in record.relations:
        tree = parse_expression(relation.expression)
        bindings = relation.literal_provenance
        lowered, used, kept = emit(tree, bindings, 0)
        if used != len(bindings):
            raise ValueError(
                f"{record.problem_id}: relation {relation.target!r} consumed "
                f"{used} of {len(bindings)} literal bindings while splitting"
            )
        env[relation.target] = evaluate(tree, env)
        if isinstance(lowered, Var):
            # The whole body was hoisted; alias the original target onto it so
            # later relations and the query keep resolving. `_renumber` folds
            # the alias away so no no-op compute line reaches the trace.
            relations.append(
                Relation(target=relation.target, expression=lowered.name)
            )
        else:
            relations.append(
                Relation(
                    target=relation.target,
                    expression=render_expression(lowered),
                    literal_provenance=kept,
                )
            )

    relations, query = _renumber(relations, query)
    return _rebuilt(record, record.facts, tuple(relations), query)


def _renumber(relations: List[Relation], query: str) -> Tuple[List[Relation], str]:
    """Rename every target to r0..rN in execution order, dropping alias hops."""

    # An alias relation (`x := y`, no operator) exists only because a body was
    # fully hoisted. Fold it away rather than shipping a no-op compute line.
    #
    # EXCEPT for the query. Four base-pool records ask for a target whose whole
    # body is a single fact reference (`r0 := a`), and the schema requires the
    # query to name a RELATION target. Folding those leaves the query pointing
    # at a fact and the record stops certifying, so the query's own alias stays.
    alias: Dict[str, str] = {}
    kept: List[Relation] = []
    for relation in relations:
        tree = parse_expression(relation.expression)
        if isinstance(tree, Var) and relation.target != query:
            alias[relation.target] = alias.get(tree.name, tree.name)
            continue
        kept.append(relation)

    mapping = {relation.target: f"r{i}" for i, relation in enumerate(kept)}

    def resolve(name: str) -> str:
        name = alias.get(name, name)
        return mapping.get(name, name)

    renamed = [
        replace(
            relation,
            target=mapping[relation.target],
            expression=render_expression(
                _rename(parse_expression(relation.expression), _ResolveMap(resolve))
            ),
        )
        for relation in kept
    ]
    return renamed, resolve(query)


class _ResolveMap(dict):
    """Mapping view so `_rename` can consult a function without a prebuilt dict."""

    def __init__(self, resolve):
        super().__init__()
        self._resolve = resolve

    def get(self, key, default=None):  # noqa: D102
        return self._resolve(key)


def _rebuilt(
    record: IRRecord,
    facts: Tuple[Fact, ...],
    relations: Tuple[Relation, ...],
    query: str,
) -> IRRecord:
    """Rebuild with executor-derived proof steps, never hand-written ones."""

    from olympiad_data.ir.executor import derive_proof_steps

    draft = IRRecord(
        problem_id=record.problem_id,
        natural_question=record.natural_question,
        facts=facts,
        relations=relations,
        query=query,
        proof_steps=(),
        answer=record.answer,
    )
    return replace(draft, proof_steps=tuple(derive_proof_steps(draft)))


_SELF_REFERENCE = re.compile(r"\b([a-z][a-z0-9_]*)\b\s*[+−×÷]\s*\b\1\b")
_QUESTION_NUMBER = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


def derivation_defect(record: IRRecord) -> str | None:
    """Why this record's derivation does not follow from its question, or None.

    **D-20, found 2026-08-10 by reading generated samples; the root cause was
    fixed upstream on 2026-08-11.** `convert_gsm8k.py` used to resolve an operand
    to a prior step's result whenever the values coincided, ahead of grounding it
    on the question. `gsm8k_train_1830`: ice is "$3.00 for a pack of 10", 15
    people x 2 lb = 30 lb = 3 packs, and because 3 packs equalled the $3 price it
    emitted ``r2 := r1 × r1`` -- packs times packs. 3 x 3 = 9 is the gold answer,
    so every gate passed. The counterfactual pass then perturbed 15 -> 16 and
    shipped **10.24 where the answer is 9.60**: `ir_perturbation` requires the
    answer to RESPOND to a perturbation, not to respond correctly.

    The converter now prefers an unclaimed question span, keys facts by span
    rather than by value, and rejects a row that leaves a question number
    unconsumed. That took the defect rate on the base pool from **21.0% to 4.4%**
    and RAISED the clean yield from 2,394 to 3,358 records.

    This function is what remains: a residual net over the two signatures.

    * ``x op x`` self-reference -- the mechanism above.
    * a number the question states that no fact and no relation literal uses.

    **It over-rejects, knowingly.** Some self-references are real ("600 miles,
    back and forth" is genuinely ``600 + 600``). At a 4.4% residual that trade is
    worth taking for a band whose whole purpose is teaching derivations; at 21%
    it would not have been, which is why the converter fix came first.

    Kept OUT of `certify_ir` on purpose: those checks also gate the MORPH
    transition shards, and retroactively rejecting records there is a separate
    decision.
    """

    for relation in record.relations:
        if _SELF_REFERENCE.search(relation.expression):
            return f"self-referencing relation {relation.expression!r}"

    seen = {fact.value for fact in record.facts}
    for relation in record.relations:
        seen.update(literal_values(parse_expression(relation.expression)))
    for token in _QUESTION_NUMBER.findall(record.natural_question):
        try:
            value = Fraction(token.replace(",", ""))
        except (ValueError, ZeroDivisionError):
            continue
        if value not in seen:
            return f"question states {token} but no fact or literal uses it"
    return None


def normalize_for_curriculum(record: IRRecord) -> IRRecord:
    """Canonical symbols, then one operation per line. Order matters: splitting
    after renaming means the generated relations already speak in symbols."""

    return split_compound_relations(canonical_fact_names(record))
