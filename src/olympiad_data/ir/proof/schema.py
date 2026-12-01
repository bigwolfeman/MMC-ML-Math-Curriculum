"""Proof IR node schema.

The arithmetic :class:`~olympiad_data.ir.schema.IRRecord` is
``facts -> relations -> query -> answer``: a straight-line DAG that COMPUTES.
A :class:`ProofRecord` is ``hypotheses -> body -> goal -> answer``, where the
body interleaves three things:

- :class:`~olympiad_data.ir.schema.Relation` — arithmetic, **imported
  unchanged** (design decision D1). Computation inside a proof is already
  solved and already certified; the proof IR does not re-solve it.
- :class:`Step` — a claim, justified by a named rule over named premises.
- :class:`CaseSplit` / :class:`Induction` — the two branching forms, each
  carrying its own coverage obligation.

Construction fails fast on SYNTAX (bad names, unparseable propositions,
forward-declared shapes). Every SEMANTIC check — does the rule exist, does the
obligation discharge, is a premise load-bearing, do the cases cover — lives in
``validators.py`` and is fail-closed but non-throwing, exactly as the
arithmetic IR splits them.

**Why the body is FLAT.** A case branch does not nest its own sub-record. It
names the flat nodes that support it. Flat keeps defined-before-use, dead-step
detection and the dependency DAG to one traversal, and it matches how the trace
actually renders — as lines, in order.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from fractions import Fraction
from typing import Iterator, Mapping

from olympiad_data.ir.expr import IDENT_RE
from olympiad_data.ir.proof.prop import (
    Domain,
    Prop,
    PropSyntaxError,
    canonicalize_prop,
    domain_values,
    free_variables,
    parse_prop,
    render_domain,
    render_prop,
)
from olympiad_data.ir.schema import Provenance, Relation

__all__ = [
    "ProofSchemaError",
    "Hypothesis",
    "Step",
    "Case",
    "CaseSplit",
    "Induction",
    "InductionKind",
    "BodyNode",
    "ProofRecord",
    "node_name",
    "node_prop",
]


class ProofSchemaError(ValueError):
    """Raised when a proof-IR component is structurally malformed."""


def _validate_name(name: str, what: str) -> None:
    if not isinstance(name, str) or IDENT_RE.match(name) is None:
        raise ProofSchemaError(
            f"invalid {what} name {name!r} (must match [a-z][a-z0-9_]*)"
        )


def _coerce_prop(value: Prop | str, what: str) -> Prop:
    """Accept either a built node or its canonical text.

    Text is parsed, which means a malformed proposition fails at CONSTRUCTION
    rather than at discharge time.
    """

    if isinstance(value, str):
        try:
            return parse_prop(value)
        except PropSyntaxError as exc:
            raise ProofSchemaError(f"{what}: {exc}") from exc
    if value is None:
        raise ProofSchemaError(f"{what} must be a proposition, got None")
    try:
        canonicalize_prop(render_prop(value))
    except (PropSyntaxError, TypeError) as exc:
        raise ProofSchemaError(f"{what} is not a renderable proposition: {exc}") from exc
    return value


# --------------------------------------------------------------------------
# Nodes
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Hypothesis:
    """A grounded input proposition — the proof analogue of ``Fact``.

    ``provenance`` reuses the arithmetic IR's type. The grounding PREDICATE is
    what differs and is genuinely harder: a ``Fact`` is grounded when the span
    contains its number, a ``Hypothesis`` when the span STATES its proposition.
    That predicate lives in ``validators.py`` and is the one part of the design
    with no existing analogue to copy.
    """

    name: str
    prop: Prop
    provenance: Provenance | None = None

    def __post_init__(self) -> None:
        _validate_name(self.name, "hypothesis")
        object.__setattr__(
            self, "prop", _coerce_prop(self.prop, f"hypothesis {self.name!r}")
        )


@dataclass(frozen=True, slots=True)
class Step:
    """``name: prop  [by rule, from premises]`` — the proof analogue of
    ``Relation``.

    ``premises`` are names of prior hypotheses, relations or nodes. This is the
    dependency edge that ``Relation`` gets for free by referring to names inside
    its expression, and that proof steps in the current curriculum do not have
    at all — ``depends_on`` appears in only 81 of 1,116 stages.

    ``rule`` is checked for REGISTRATION in ``validators.py``, not here, so the
    schema stays importable without the registry.
    """

    name: str
    prop: Prop
    rule: str
    premises: tuple[str, ...] = field(default=())
    args: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate_name(self.name, "step")
        object.__setattr__(self, "prop", _coerce_prop(self.prop, f"step {self.name!r}"))
        if not isinstance(self.rule, str) or not self.rule.strip():
            raise ProofSchemaError(f"step {self.name!r} needs a rule id")
        premises = tuple(self.premises)
        for premise in premises:
            _validate_name(premise, f"step {self.name!r} premise")
        if len(set(premises)) != len(premises):
            raise ProofSchemaError(
                f"step {self.name!r} lists a premise twice: {premises!r}"
            )
        if self.name in premises:
            raise ProofSchemaError(f"step {self.name!r} cites itself as a premise")
        object.__setattr__(self, "premises", premises)
        object.__setattr__(self, "args", dict(self.args))


@dataclass(frozen=True, slots=True)
class Case:
    """One branch of a :class:`CaseSplit`.

    ``guard`` constrains the split variable; ``conclusion`` is what holds under
    that guard; ``support`` names the flat body nodes that establish it.
    """

    guard: Prop
    conclusion: Prop
    support: tuple[str, ...] = field(default=())

    def __post_init__(self) -> None:
        object.__setattr__(self, "guard", _coerce_prop(self.guard, "case guard"))
        object.__setattr__(
            self, "conclusion", _coerce_prop(self.conclusion, "case conclusion")
        )
        support = tuple(self.support)
        for name in support:
            _validate_name(name, "case support")
        object.__setattr__(self, "support", support)


@dataclass(frozen=True, slots=True)
class CaseSplit:
    """Disjunction elimination over a BOUNDED split variable.

    Coverage is decidable by construction: ``∀ var ∈ domain: ⋁ guards`` is a
    bounded universal claim, which :func:`~olympiad_data.ir.proof.prop
    .evaluate_prop` already decides. It is ALSO routed to the independent
    ``finite_branch_partition`` / ``modular_branch_exhaustive`` z3 obligations —
    two backends, deliberately not sharing an evaluator (design decision D5).

    Case ORDER is canonical (the builder must emit ascending guard order) so the
    trace SHAPE stays a function of the question. That is the pretraining
    contract's hard requirement, and a case split is exactly where a generator
    would otherwise leak a free choice into the target.
    """

    name: str
    prop: Prop
    var: str
    domain: Domain
    cases: tuple[Case, ...]

    def __post_init__(self) -> None:
        _validate_name(self.name, "case split")
        _validate_name(self.var, "case split variable")
        object.__setattr__(
            self, "prop", _coerce_prop(self.prop, f"case split {self.name!r}")
        )
        cases = tuple(self.cases)
        if len(cases) < 2:
            raise ProofSchemaError(
                f"case split {self.name!r} needs at least 2 cases, got {len(cases)}"
            )
        object.__setattr__(self, "cases", cases)
        # Fail fast if the domain is not enumerable; coverage is meaningless
        # otherwise and the validator would have to guess.
        domain_values(self.domain)
        for index, case in enumerate(cases):
            stray = set(free_variables(case.guard)) - {self.var}
            if stray:
                raise ProofSchemaError(
                    f"case split {self.name!r} case {index}: guard reads "
                    f"{sorted(stray)!r} but may only constrain {self.var!r}"
                )


class InductionKind(str):
    """``weak`` (n -> n+1) or ``strong`` (all m <= n -> n+1)."""

    WEAK = "weak"
    STRONG = "strong"


@dataclass(frozen=True, slots=True)
class Induction:
    """Induction over ``var`` from ``base``.

    Both obligations are required and named separately, so a record cannot
    certify with a base case and a hand-wave: ``base_step`` must establish
    ``prop[var := base]`` and ``induction_step`` must establish the implication.

    The induction STEP is the one place an unbounded claim enters this IR. It
    does not get a free pass: it is discharged by a registered rule like any
    other step, and if no rule can decide it the record fails rather than
    certifying. See design decision D4 — UNKNOWN is not VERIFIED.
    """

    name: str
    prop: Prop
    var: str
    base: int
    kind: str
    base_step: str
    induction_step: str

    def __post_init__(self) -> None:
        _validate_name(self.name, "induction")
        _validate_name(self.var, "induction variable")
        _validate_name(self.base_step, "induction base step")
        _validate_name(self.induction_step, "induction step")
        object.__setattr__(
            self, "prop", _coerce_prop(self.prop, f"induction {self.name!r}")
        )
        if self.kind not in {InductionKind.WEAK, InductionKind.STRONG}:
            raise ProofSchemaError(
                f"induction {self.name!r}: kind must be 'weak' or 'strong', "
                f"got {self.kind!r}"
            )
        if not isinstance(self.base, int) or isinstance(self.base, bool):
            raise ProofSchemaError(
                f"induction {self.name!r}: base must be an int, got {self.base!r}"
            )
        if self.base_step == self.induction_step:
            raise ProofSchemaError(
                f"induction {self.name!r}: base and induction step are the same "
                f"node {self.base_step!r} — that is one obligation, not two"
            )


BodyNode = Relation | Step | CaseSplit | Induction


def node_name(node: BodyNode) -> str:
    """The name a later node refers to this one by.

    ``Relation`` calls it ``target``; everything else calls it ``name``. One
    helper rather than a wrapper type, so the arithmetic node stays importable
    unchanged.
    """

    if isinstance(node, Relation):
        return node.target
    return node.name


def node_prop(node: BodyNode) -> Prop | None:
    """The proposition a node establishes, or ``None`` for a computation."""

    if isinstance(node, Relation):
        return None
    return node.prop


# --------------------------------------------------------------------------
# Record
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ProofRecord:
    """One certified-source proof record."""

    problem_id: str
    natural_question: str
    hypotheses: tuple[Hypothesis, ...]
    body: tuple[BodyNode, ...]
    goal: str
    answer: str = ""

    def __post_init__(self) -> None:
        if not self.problem_id:
            raise ProofSchemaError("problem_id must be non-empty")
        object.__setattr__(self, "hypotheses", tuple(self.hypotheses))
        object.__setattr__(self, "body", tuple(self.body))
        _validate_name(self.goal, "goal")
        if not self.body:
            raise ProofSchemaError(
                f"{self.problem_id}: a proof record with an empty body proves "
                f"nothing"
            )
        for node in self.body:
            if not isinstance(node, (Relation, Step, CaseSplit, Induction)):
                raise ProofSchemaError(
                    f"{self.problem_id}: body holds {type(node).__name__}, which "
                    f"is not a proof-IR node"
                )
        names = [h.name for h in self.hypotheses] + [node_name(n) for n in self.body]
        duplicates = sorted({n for n in names if names.count(n) > 1})
        if duplicates:
            raise ProofSchemaError(
                f"{self.problem_id}: duplicate node names {duplicates!r}"
            )
        if self.goal not in names:
            raise ProofSchemaError(
                f"{self.problem_id}: goal {self.goal!r} is not a declared node; "
                f"have {names!r}"
            )

    # -- structural helpers -------------------------------------------------

    def hypothesis_names(self) -> tuple[str, ...]:
        return tuple(h.name for h in self.hypotheses)

    def body_names(self) -> tuple[str, ...]:
        return tuple(node_name(n) for n in self.body)

    def node(self, name: str) -> Hypothesis | BodyNode:
        for hypothesis in self.hypotheses:
            if hypothesis.name == name:
                return hypothesis
        for node in self.body:
            if node_name(node) == name:
                return node
        raise ProofSchemaError(f"{self.problem_id}: no node named {name!r}")

    def steps(self) -> Iterator[Step]:
        for node in self.body:
            if isinstance(node, Step):
                yield node

    def dependencies(self, name: str) -> tuple[str, ...]:
        """Names a node reads, in declaration order.

        For ``Relation`` this is the free variables of its expression — the
        same edge the arithmetic IR already walks. For a proof node it is the
        explicit premise list plus, for a case split, every case's support.
        """

        node = self.node(name)
        if isinstance(node, Hypothesis):
            return ()
        if isinstance(node, Relation):
            from olympiad_data.ir.expr import free_variables as expr_free
            from olympiad_data.ir.expr import parse_expression

            return expr_free(parse_expression(node.expression))
        if isinstance(node, Step):
            return node.premises
        if isinstance(node, CaseSplit):
            seen: list[str] = []
            for case in node.cases:
                for support in case.support:
                    if support not in seen:
                        seen.append(support)
            return tuple(seen)
        if isinstance(node, Induction):
            return (node.base_step, node.induction_step)
        raise ProofSchemaError(f"cannot take dependencies of {node!r}")

    def semantic_signature(
        self,
    ) -> tuple[
        tuple[tuple[str, str], ...],
        tuple[tuple[str, ...], ...],
        str,
        str,
    ]:
        """The renderable projection — the equality domain of the round trip.

        Provenance and ``args`` are source-side metadata the rendered trace
        intentionally omits, exactly as ``IRRecord.semantic_signature`` omits
        ``entity``/``attribute``/``provenance``.
        """

        hypotheses = tuple(
            (h.name, render_prop(h.prop)) for h in self.hypotheses
        )
        body: list[tuple[str, ...]] = []
        for node in self.body:
            if isinstance(node, Relation):
                body.append(("relation", node.target, node.expression))
            elif isinstance(node, Step):
                body.append(
                    ("step", node.name, render_prop(node.prop), node.rule)
                    + node.premises
                )
            elif isinstance(node, CaseSplit):
                body.append(
                    (
                        "case_split",
                        node.name,
                        render_prop(node.prop),
                        node.var,
                        render_domain(node.domain),
                    )
                    + tuple(
                        f"{render_prop(c.guard)}⇒{render_prop(c.conclusion)}"
                        for c in node.cases
                    )
                )
            elif isinstance(node, Induction):
                body.append(
                    (
                        "induction",
                        node.name,
                        render_prop(node.prop),
                        node.var,
                        str(node.base),
                        node.kind,
                        node.base_step,
                        node.induction_step,
                    )
                )
        return (hypotheses, tuple(body), self.goal, self.answer)

    def without_premise(self, step_name: str, premise: str) -> "ProofRecord":
        """A copy with one premise removed from one step.

        This is the mechanism behind the ``premise_relevance`` obligation — the
        proof analogue of ``IRRecord.with_fact_value``. Drop a premise and the
        step must STOP discharging; if it still discharges, the premise was
        decoration and the step is ceremony.
        """

        target = self.node(step_name)
        if not isinstance(target, Step):
            raise ProofSchemaError(
                f"{self.problem_id}: {step_name!r} is a "
                f"{type(target).__name__}, not a Step"
            )
        if premise not in target.premises:
            raise ProofSchemaError(
                f"{self.problem_id}: step {step_name!r} does not cite {premise!r}"
            )
        stripped = replace(
            target,
            premises=tuple(p for p in target.premises if p != premise),
        )
        body = tuple(
            stripped if node_name(node) == step_name else node for node in self.body
        )
        return replace(self, body=body)
