"""Stage 18 formalization-bridge generators.

2026-07-19 grammar rewrite (band B, family 18). Every substage now:

* grounds the question — it states the actual math data the trace consumes,
  never generator-internal lane vocabulary or a decorative parameter;
* promotes the computed value into the ``answer:`` channel — the 10x-weighted
  answer tokens carry the numeric content of the leaf, not a status string;
* deletes the ``signals:`` / ``legal_transform:`` English-prose lines (they were
  lane-constant noise the model could not predict);
* is deterministic — the trace is a function of the visible question data, so
  the same question can never map to two different traces.

The oracle-parsed surfaces are preserved verbatim in ASCII form (the leaf/
schema regexes are ASCII: ``f(x)=``, ``(a-b)^2``, ``<-``, ``modulus=``). Every
substage still certifies at C2 (verified by scratchpad/gate_fam18.py).
"""

from __future__ import annotations

import random
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

__all__ = [
    "ClaimExtractionGenerator",
    "LemmaDependencyGraphGenerator",
    "GivensGoalNormalizationGenerator",
    "AlgebraLeafVerificationGenerator",
    "GeometryLeafVerificationGenerator",
    "ContradictionSkeletonGenerator",
    "CaseProofSkeletonGenerator",
    "FinalProofAssemblyGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _fmt(value: int) -> str:
    return f"{value:,}"


def _linear_expr(slope: int, intercept: int) -> str:
    expr = f"{_fmt(slope)}x"
    if intercept > 0:
        return f"{expr}+{_fmt(intercept)}"
    if intercept < 0:
        return f"{expr}-{_fmt(abs(intercept))}"
    return expr


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _selected_problem_type(rng: random.Random, requested: str | None, allowed: list[str]) -> str:
    if requested in allowed:
        return requested
    return rng.choice(tuple(allowed))


def _topo_order(nodes: tuple[str, ...], edges: dict[str, tuple[str, ...]]) -> list[str]:
    """Deterministic topological build order (Kahn, sorted tie-break by label).

    Every valid build order of a DAG is legal; we pin a single canonical one so
    the answer channel is not unlearnable non-unique target noise.
    """

    indeg = {n: 0 for n in nodes}
    children: dict[str, list[str]] = {n: [] for n in nodes}
    for node, deps in edges.items():
        for dep in deps:
            children[dep].append(node)
            indeg[node] += 1
    ready = sorted(n for n in nodes if indeg[n] == 0)
    order: list[str] = []
    while ready:
        node = ready.pop(0)
        order.append(node)
        for child in sorted(children[node]):
            indeg[child] -= 1
            if indeg[child] == 0:
                ready.append(child)
        ready.sort()
    return order


class _Stage18Base(ProblemGenerator):
    _stage: str
    _domain: Domain
    _problem_types: list[str]

    @property
    def stage(self) -> str:
        return self._stage

    @property
    def domain(self) -> Domain:
        return self._domain

    @property
    def problem_types(self) -> list[str]:
        return self._problem_types

    def generate_reasoning(self, problem_data):
        return ()

    def _problem(self, *, question: str, steps: tuple[ReasoningStep, ...], answer: str, problem_type: str) -> Problem:
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=1.0,
            symbolic_answer=answer,
        )


@GeneratorRegistry.register("claim_extraction_18_1")
class ClaimExtractionGenerator(_Stage18Base):
    _stage = "18.1"
    _domain = Domain.ALGEBRA
    _problem_types = [
        "extract_diff_of_squares",
        "extract_square_gap",
        "extract_affine_claim",
        "extract_product_sum",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)

        if selected_type == "extract_diff_of_squares":
            # a+b=S, a-b=D (same parity so a,b integer); target a^2-b^2 = S*D.
            a = rng.choice((2, 3, 5, 7, 10, 12, 25, 50, 100))
            b = rng.choice((1, 2, 4, 6, 9, 11))
            if b >= a:
                a, b = a + b, b  # keep a > b so a-b > 0
            s, d = a + b, a - b
            value = s * d
            question = _question(
                rng,
                (
                    "Extract the claim atoms for: if $a+b={s}$ and $a-b={d}$, instantiate $a^2-b^2$.",
                    "If $a+b={s}$ and $a-b={d}$, name the claim atoms and instantiate the target $a^2-b^2$.",
                    "Given $a+b={s}$, $a-b={d}$: list the formal claims, then instantiate $a^2-b^2$.",
                    "Formalize the difference-of-squares statement with $a+b={s}$, $a-b={d}$ and give $a^2-b^2$.",
                ),
                s=_fmt(s),
                d=_fmt(d),
            )
            claims = (
                _step(f"claim: C1=a+b={_fmt(s)}", "claim"),
                _step(f"claim: C2=a-b={_fmt(d)}", "claim"),
                _step("claim: C3=a^2-b^2=(a+b)(a-b)", "claim"),
            )
            eval_line = _step(f"eval: a^2-b^2={_fmt(s)}*{_fmt(d)}={_fmt(value)}", "eval")
            check = _step(f"check: claims cover {{C1,C2,C3}}; ({_fmt(s)})({_fmt(d)})={_fmt(value)}", "check")

        elif selected_type == "extract_square_gap":
            a = rng.choice((1, 2, 5, 9, 10, 13, 25, 100))
            b = rng.choice((1, 3, 4, 7, 11))
            value = (a - b) * (a - b)
            question = _question(
                rng,
                (
                    "Extract the claim atoms for the square-gap statement with $a={a}$, $b={b}$; instantiate $a^2+b^2-2ab$.",
                    "For $a={a}$, $b={b}$, name the AM-GM gap claims and instantiate $a^2+b^2-2ab$.",
                    "Formalize $a^2+b^2\\ge 2ab$ at $a={a}$, $b={b}$ into claims and give the gap value.",
                    "Split the nonnegative-square argument for $a={a}$, $b={b}$ into claims; instantiate the gap.",
                ),
                a=_fmt(a),
                b=_fmt(b),
            )
            claims = (
                _step(f"claim: C1=a={_fmt(a)}", "claim"),
                _step(f"claim: C2=b={_fmt(b)}", "claim"),
                _step("claim: C3=a^2+b^2-2ab=(a-b)^2", "claim"),
            )
            eval_line = _step(f"eval: (a-b)^2=({_fmt(a)}-{_fmt(b)})^2={_fmt(value)}", "eval")
            check = _step(f"check: claims cover {{C1,C2,C3}}; ({_fmt(a - b)})^2={_fmt(value)}", "check")

        elif selected_type == "extract_affine_claim":
            slope = rng.choice((1, 2, 3, 7, 10))
            intercept = rng.choice((-100, -10, -4, 0, 5, 12, 99))
            target = rng.choice((0, 1, 2, 9, 12, 50, 100))
            value = slope * target + intercept
            expr = _linear_expr(slope, intercept)
            question = _question(
                rng,
                (
                    "Extract the claim atoms for $f(x)={expr}$ at $x={t}$; instantiate $f({t})$.",
                    "For $f(x)={expr}$, name the claims and instantiate the value $f({t})$.",
                    "Formalize the affine evaluation $f(x)={expr}$, $x={t}$ into claims; give $f({t})$.",
                    "List the claim atoms behind $f({t})$ when $f(x)={expr}$.",
                ),
                expr=expr,
                t=_fmt(target),
            )
            claims = (
                _step(f"claim: C1=f(x)={expr}", "claim"),
                _step(f"claim: C2=x={_fmt(target)}", "claim"),
                _step(f"claim: C3=f({_fmt(target)})={_fmt(slope)}*{_fmt(target)}{'+' if intercept >= 0 else '-'}{_fmt(abs(intercept))}", "claim"),
            )
            eval_line = _step(f"eval: f({_fmt(target)})={_fmt(slope * target)}{'+' if intercept >= 0 else '-'}{_fmt(abs(intercept))}={_fmt(value)}", "eval")
            check = _step(f"check: claims cover {{C1,C2,C3}}; {_fmt(slope)}*{_fmt(target)}{'+' if intercept >= 0 else '-'}{_fmt(abs(intercept))}={_fmt(value)}", "check")

        else:  # extract_product_sum: a+b=S, ab=P -> a^2+b^2 = S^2 - 2P
            s = rng.choice((3, 5, 7, 10, 12, 20, 50, 100))
            p = rng.choice((1, 2, 4, 6, 9, 11))
            value = s * s - 2 * p
            question = _question(
                rng,
                (
                    "Extract the claim atoms for: if $a+b={s}$ and $ab={p}$, instantiate $a^2+b^2$.",
                    "If $a+b={s}$ and $ab={p}$, name the claims and instantiate $a^2+b^2$.",
                    "Given $a+b={s}$, $ab={p}$: list claims and instantiate $a^2+b^2=(a+b)^2-2ab$.",
                    "Formalize the sum-product statement $a+b={s}$, $ab={p}$ and give $a^2+b^2$.",
                ),
                s=_fmt(s),
                p=_fmt(p),
            )
            claims = (
                _step(f"claim: C1=a+b={_fmt(s)}", "claim"),
                _step(f"claim: C2=ab={_fmt(p)}", "claim"),
                _step("claim: C3=a^2+b^2=(a+b)^2-2ab", "claim"),
            )
            eval_line = _step(f"eval: a^2+b^2={_fmt(s)}^2-2*{_fmt(p)}={_fmt(value)}", "eval")
            check = _step(f"check: claims cover {{C1,C2,C3}}; {_fmt(s * s)}-{_fmt(2 * p)}={_fmt(value)}", "check")

        steps = (
            _step("given: " + self._given_line(selected_type), "given"),
            _step("goal: ⊢ target ⟵ {C1,C2,C3}", "goal"),
            _step("use: claim_extraction", "use"),
            *claims,
            eval_line,
            check,
            _step(f"answer: {_fmt(value)}", "answer"),
        )
        return self._problem(question=question, steps=steps, answer=_fmt(value), problem_type=selected_type)

    @staticmethod
    def _given_line(selected_type: str) -> str:
        return {
            "extract_diff_of_squares": "a,b integer; difference-of-squares statement",
            "extract_square_gap": "a,b integer; square-gap statement",
            "extract_affine_claim": "x integer; affine evaluation statement",
            "extract_product_sum": "a,b integer; sum-product statement",
        }[selected_type]


@GeneratorRegistry.register("lemma_dependency_graph_18_2")
class LemmaDependencyGraphGenerator(_Stage18Base):
    _stage = "18.2"
    _domain = Domain.ALGEBRA
    _problem_types = [
        "chain_dependency_graph",
        "diamond_dependency_graph",
        "branch_merge_dependency_graph",
        "cycle_reject_dependency_graph",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        # Sample distinct lemma labels for structural roles (entropy: shape x labels).
        labels = rng.sample(("L1", "L2", "L3", "L4", "L5", "L6"), 4)

        if selected_type == "diamond_dependency_graph":
            base, left, right, top = labels
            edges = {left: (base,), right: (base,), top: (left, right)}
            declared = (base, left, right, top)
            edge_text = f"{left} needs {base}; {right} needs {base}; {top} needs {left},{right}"
        elif selected_type == "branch_merge_dependency_graph":
            p, q, tgt, _ = labels
            edges = {tgt: (p, q)}
            declared = (p, q, tgt)
            edge_text = f"{tgt} needs {p},{q}"
        elif selected_type == "cycle_reject_dependency_graph":
            # Honest acyclic chain a->b->c PLUS a proposed back-edge a needs c that
            # would close a cycle. Only the acyclic edges are emitted as depends_on;
            # the reject line names the offending edge. Answer = the rejected edge.
            a, b, c, _ = labels
            edges = {b: (a,), c: (b,)}
            declared = (a, b, c)
            offending = f"{a}<-{c}"
            question = _question(
                rng,
                (
                    "Lemmas {a}, {b} (needs {a}), {c} (needs {b}); a proposed edge {a} needs {c} is added. Emit the legal edges and reject any that break acyclicity.",
                    "Build the dependency ledger for {a}, {b} needs {a}, {c} needs {b}, plus proposed {a} needs {c}; report the rejected edge.",
                    "Given chain {a} -> {b} -> {c} and a back-edge {a} needs {c}: emit legal edges, reject the cycle-closing one.",
                ),
                a=a,
                b=b,
                c=c,
            )
            steps = (
                _step(f"given: lemmas {a},{b},{c}; edges {b}<-{a}, {c}<-{b}; proposed {a}<-{c}", "given"),
                _step("goal: ⊢ DAG(edges)∧¬cycle", "goal"),
                _step("use: dependency_graph", "use"),
                _step(f"lemma: {a} leaf lemma", "lemma"),
                _step(f"lemma: {b} needs {a}", "lemma"),
                _step(f"lemma: {c} needs {b}", "lemma"),
                _step(f"depends_on: {b} <- {{{a}}}", "depends_on"),
                _step(f"depends_on: {c} <- {{{b}}}", "depends_on"),
                _step(f"reject: {offending} closes a cycle {a}->{b}->{c}->{a}", "reject"),
                _step(f"check: dependency target ⊆ declared; reject edge {offending}", "check"),
                _step(f"answer: reject {offending}", "answer"),
            )
            return self._problem(question=question, steps=steps, answer=f"reject {offending}", problem_type=selected_type)
        else:  # chain_dependency_graph
            a, b, c, _ = labels
            edges = {b: (a,), c: (b,)}
            declared = (a, b, c)
            edge_text = f"{b} needs {a}; {c} needs {b}"

        order = _topo_order(declared, edges)
        answer = ",".join(order)
        question = _question(
            rng,
            (
                "Lemmas with dependencies: {edges}. Emit the dependency edges and a valid build order.",
                "Given lemma dependencies {edges}, record the edges and output a valid build order.",
                "Build the dependency graph and a legal assembly order for: {edges}.",
                "For the dependency ledger {edges}, emit edges and the build order.",
            ),
            edges=edge_text,
        )
        lemma_lines = tuple(_step(f"lemma: {label} node", "lemma") for label in declared)
        depends_lines = tuple(
            _step(f"depends_on: {node} <- {{{', '.join(deps)}}}", "depends_on")
            for node, deps in edges.items()
        )
        steps = (
            _step(f"given: lemmas {','.join(declared)}; dependency edges declared", "given"),
            _step("goal: ⊢ DAG∧topo_order", "goal"),
            _step("use: dependency_graph", "use"),
            *lemma_lines,
            *depends_lines,
            _step("check: dependency target ⊆ declared", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return self._problem(question=question, steps=steps, answer=answer, problem_type=selected_type)


@GeneratorRegistry.register("givens_goal_normalization_18_3")
class GivensGoalNormalizationGenerator(_Stage18Base):
    _stage = "18.3"
    _domain = Domain.ALGEBRA
    _problem_types = [
        "normalize_affine_value_goal",
        "normalize_integer_domain_goal",
        "normalize_boundary_target_goal",
        "normalize_negative_intercept_goal",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        slope = rng.choice((1, 2, 3, 9, 10))
        intercept_pool = (-100, -10, -1, 0, 1, 10, 99, 100)
        if selected_type == "normalize_negative_intercept_goal":
            intercept_pool = (-100, -10, -1)
        intercept = rng.choice(intercept_pool)
        target = rng.choice((0, 1, 2, 9, 10, 99, 100, 1_000))
        value = slope * target + intercept
        expression = _linear_expr(slope, intercept)
        question = _question(
            rng,
            (
                "Normalize the givens and goal for evaluating $f(x)={expr}$ at x={target}, and give $f({target})$.",
                "Put the affine value statement $f(x)={expr}$ at $x={target}$ into validator-ready form and compute $f({target})$.",
                "Extract normalized givens from $f(x)={expr}$ at $x={target}$ and output the exact value.",
                "Convert the affine evaluation $f(x)={expr}$, $x={target}$ into proof-state atoms and give $f({target})$.",
                "Bridge the integer-domain affine goal $f(x)={expr}$ at $x={target}$ to its value.",
            ),
            expr=expression,
            target=_fmt(target),
        )
        steps = (
            _step(f"given: affine candidate f(x)={expression}; target={_fmt(target)}", "given"),
            _step("goal: ⊢ target ↦ affine_value", "goal"),
            _step("use: affine_value", "use"),
            _step("normalize: variable x in Int", "normalize"),
            _step(f"sub: x={_fmt(target)} -> f({_fmt(target)})={_fmt(slope)}*{_fmt(target)}{'+' if intercept >= 0 else '-'}{_fmt(abs(intercept))}", "sub"),
            _step(f"eval: {_fmt(slope * target)}{'+' if intercept >= 0 else '-'}{_fmt(abs(intercept))}={_fmt(value)}", "eval"),
            _step(f"prove_leaf: L_value affine_value f(x)={expression} target={_fmt(target)} value={_fmt(value)}", "prove_leaf"),
            _step("verified_by: L_value <- algebra_affine_value", "verified_by"),
            _step(f"check: f({_fmt(target)})={_fmt(value)} ⟵ normalize", "check"),
            _step(f"answer: {_fmt(value)}", "answer"),
        )
        return self._problem(question=question, steps=steps, answer=_fmt(value), problem_type=selected_type)


@GeneratorRegistry.register("algebra_leaf_verification_18_4")
class AlgebraLeafVerificationGenerator(_Stage18Base):
    _stage = "18.4"
    _domain = Domain.ALGEBRA
    _problem_types = [
        "verify_inequality_gap_leaf",
        "verify_equality_gap_leaf",
        "verify_positive_domain_gap_leaf",
        "verify_boundary_gap_leaf",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        a = rng.choice((1, 2, 9, 10, 99, 100))
        if selected_type == "verify_equality_gap_leaf":
            b = a  # documented equality edge: gap 0, answer 0
        else:
            b = rng.choice((1, 3, 10, 100))
        gap = (a - b) * (a - b)
        equality = "a=b" if a == b else "a!=b"
        question = _question(
            rng,
            (
                "Compute the square gap $a^2+b^2-2ab$ for $a={a}$, $b={b}$ and verify the leaf.",
                "Verify the inequality-gap leaf for positive $a={a}$, $b={b}$: compute the exact gap.",
                "For $a={a}$, $b={b}$, compute $(a-b)^2$ and check the nonnegative-square leaf.",
                "Verify the square-gap proof leaf for $a={a}$, $b={b}$; report the gap.",
                "Compute the exact gap in $a^2+b^2\\ge 2ab$ for $a={a}$, $b={b}$.",
            ),
            a=_fmt(a),
            b=_fmt(b),
        )
        steps = (
            _step(f"given: a={_fmt(a)}, b={_fmt(b)}, domain=positive", "given"),
            _step("goal: verify exact inequality-gap proof atom", "goal"),
            _step("use: inequality_gap", "use"),
            _step("rw: a^2+b^2-2ab=(a-b)^2", "rw"),
            _step(f"eval: (a-b)^2=({_fmt(a)}-{_fmt(b)})^2={_fmt(gap)}", "eval"),
            _step(f"prove_leaf: L_gap inequality_gap value=(a-b)^2={_fmt(gap)} equality={equality}", "prove_leaf"),
            _step("verified_by: L_gap <- algebra_inequality_gap", "verified_by"),
            _step(f"check: {_fmt(a)}^2+{_fmt(b)}^2-2*{_fmt(a)}*{_fmt(b)}={_fmt(gap)}", "check"),
            _step(f"answer: {_fmt(gap)}", "answer"),
        )
        return self._problem(question=question, steps=steps, answer=_fmt(gap), problem_type=selected_type)


@GeneratorRegistry.register("geometry_leaf_verification_18_5")
class GeometryLeafVerificationGenerator(_Stage18Base):
    _stage = "18.5"
    _domain = Domain.GEOMETRY
    _problem_types = [
        "verify_distance_leaf",
        "verify_axis_distance_leaf",
        "verify_diagonal_distance_leaf",
        "verify_large_coordinate_leaf",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        dx_pool = (1, 3, 4, 9, 10, 99, 100)
        dy_pool = (1, 4, 10, 99, 100)
        if selected_type == "verify_axis_distance_leaf":
            dy_pool = (0,)
        elif selected_type == "verify_diagonal_distance_leaf":
            dx_pool = (3, 4, 9, 10)
            dy_pool = dx_pool
        elif selected_type == "verify_large_coordinate_leaf":
            dx_pool = (99, 100)
            dy_pool = (99, 100)
        dx = rng.choice(dx_pool)
        dy = rng.choice(dy_pool)
        dist2 = dx * dx + dy * dy
        # NOTE: the geometry oracle (geometry.py:1213) hard-requires the anchor
        # A=(0,0); sampling both endpoints would need a shared-oracle change (out
        # of family-18 scope), so B's coordinates carry the full sampled entropy.
        question = _question(
            rng,
            (
                "Compute the squared distance $AB^2$ from $A=(0,0)$ to $B=({dx},{dy})$.",
                "Verify the coordinate-distance leaf for $A=(0,0)$, $B=({dx},{dy})$; give $AB^2$.",
                "For $A=(0,0)$ and $B=({dx},{dy})$, compute the squared distance leaf.",
                "Compute $AB^2$ for the segment from $(0,0)$ to $({dx},{dy})$.",
                "Verify the metric leaf $AB^2$ for $B=({dx},{dy})$ anchored at the origin.",
            ),
            dx=_fmt(dx),
            dy=_fmt(dy),
        )
        steps = (
            _step(f"given: A=(0,0), B=({_fmt(dx)},{_fmt(dy)})", "given"),
            _step("goal: ⊢ verify(d²)-leaf", "goal"),
            _step("use: coordinate_distance", "use"),
            _step(f"claim: L_dist=AB^2={_fmt(dx)}^2+{_fmt(dy)}^2", "claim"),
            _step("prove_leaf: L_dist", "prove_leaf"),
            _step("verified_by: L_dist <- geometry_coordinate_distance", "verified_by"),
            _step(f"check: AB^2={_fmt(dist2)}", "check"),
            _step(f"answer: {_fmt(dist2)}", "answer"),
        )
        return self._problem(question=question, steps=steps, answer=_fmt(dist2), problem_type=selected_type)


@GeneratorRegistry.register("contradiction_skeleton_18_6")
class ContradictionSkeletonGenerator(_Stage18Base):
    _stage = "18.6"
    _domain = Domain.NUMBER_THEORY
    _problem_types = [
        "modular_contradiction_skeleton",
        "residue_table_contradiction",
        "assumption_refutation_skeleton",
        "impossible_square_residue_skeleton",
    ]

    # Non-square residues per modulus (target must be a genuine non-residue so the
    # refutation is real). Residue tables are recomputed by the nt oracle.
    _NONRESIDUES = {
        3: (2,),
        4: (2, 3),
        5: (2, 3),
        8: (2, 3, 5, 6, 7),
        9: (2, 3, 5, 6, 8),
    }

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        modulus = rng.choice((3, 4, 5, 8, 9))
        target = rng.choice(self._NONRESIDUES[modulus])
        residues = sorted({(x * x) % modulus for x in range(modulus)})
        residue_set = "{" + ",".join(str(r) for r in residues) + "}"
        question = _question(
            rng,
            (
                "Which residues mod {m} are integer squares? Certify $x^2\\equiv {t}\\pmod {m}$ is impossible.",
                "Build the contradiction skeleton for $x^2\\equiv {t}\\pmod {m}$; report the square-residue set.",
                "Refute $x^2\\equiv {t}\\pmod {m}$ via the complete square-residue table mod {m}.",
                "Certify no integer $x$ has $x^2\\equiv {t}\\pmod {m}$; give the squares mod {m}.",
                "Structure the proof by contradiction for square residue {t} mod {m} and list the residues.",
            ),
            m=modulus,
            t=target,
        )
        steps = (
            _step(f"given: x^2=={target} (mod {modulus})", "given"),
            _step(f"goal: square residues mod {modulus}; refute target {target}", "goal"),
            _step("use: quadratic_residue_table", "use"),
            _step(f"claim: H_assume exists integer x with x^2=={target} mod {modulus}", "claim"),
            _step(f"lemma: L_qr square-residue table mod {modulus} = {residue_set}", "lemma"),
            _step(f"eval: {{x^2 mod {modulus} : x in 0..{modulus - 1}}} = {residue_set}", "eval"),
            _step("depends_on: contradiction <- {H_assume, L_qr}", "depends_on"),
            _step(
                "check: expected_refutation=quadratic_residue; "
                f"mode=assumption_to_contradiction; modulus={modulus}; target={target}; residues={residue_set}",
                "check",
            ),
            _step(f"answer: {residue_set}", "answer"),
        )
        return self._problem(question=question, steps=steps, answer=residue_set, problem_type=selected_type)


@GeneratorRegistry.register("case_proof_skeleton_18_7")
class CaseProofSkeletonGenerator(_Stage18Base):
    _stage = "18.7"
    _domain = Domain.ALGEBRA
    _problem_types = [
        "parity_branch_coverage_atom",
        "mod3_branch_coverage_atom",
        "mod4_branch_coverage_atom",
        "mod6_branch_coverage_atom",
    ]

    _MODULI = {
        "parity_branch_coverage_atom": 2,
        "mod3_branch_coverage_atom": 3,
        "mod4_branch_coverage_atom": 4,
        "mod6_branch_coverage_atom": 6,
    }

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        modulus = self._MODULI[selected_type]
        residues = tuple(range(modulus))
        residue_set = "{" + ",".join(str(r) for r in residues) + "}"
        question = _question(
            rng,
            (
                "Declare the exhaustive residue cases mod {m} for an integer $n$, with coverage certified.",
                "Emit the exhaustive residue partition mod {m} and certify it covers every integer.",
                "Build the case-proof skeleton splitting an integer $n$ by residue mod {m}.",
                "Declare the {m}-way residue partition of $\\mathbb{{Z}}$ and check exhaustiveness.",
                "Certify the residue classes mod {m} partition all integers; report the partition.",
            ),
            m=modulus,
        )
        steps = (
            _step(f"given: integer n; cases mod {modulus}", "given"),
            _step(f"goal: ⊢ ⋃residue ≡ ℤ (mod {modulus})", "goal"),
            _step("use: branch_exhaustive", "use"),
            _step(f"claim: L_cases residues mod {modulus} partition Z", "claim"),
            _step(f"branch_exhaustive: modulus={modulus} residues={residue_set}", "branch_exhaustive"),
            _step(f"prove_leaf: L_cases branch_coverage modulus={modulus} residues={residue_set}", "prove_leaf"),
            _step(f"verified_by: L_cases <- branch_exhaustive:modulus={modulus},residues={residue_set}", "verified_by"),
            _step(f"check: {modulus} classes, pairwise disjoint, cover Z mod {modulus}", "check"),
            _step(f"answer: {residue_set}", "answer"),
        )
        return self._problem(question=question, steps=steps, answer=residue_set, problem_type=selected_type)


@GeneratorRegistry.register("proof_assembly_18_8")
class FinalProofAssemblyGenerator(_Stage18Base):
    _stage = "18.8"
    _domain = Domain.ALGEBRA
    _problem_types = [
        "assemble_three_leaf_proof",
        "assemble_branch_leaf_proof",
        "assemble_dependency_checked_proof",
        "assemble_boundary_ledger_proof",
    ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected_type = _selected_problem_type(rng, problem_type, self.problem_types)
        a = rng.choice((2, 3, 7, 10, 13, 26, 100, 101))
        b = rng.choice((1, 4, 6, 25))
        if b >= a:
            a, b = a + b, b
        gap = (a - b) * (a - b)
        question = _question(
            rng,
            (
                "Assemble the checked square-gap leaf for $a={a}$, $b={b}$ and report the certified gap.",
                "From the verified leaf, assemble the proof for $a={a}$, $b={b}$; give $(a-b)^2$.",
                "Assemble the final square-gap proof for $a={a}$, $b={b}$ and output the gap value.",
                "Join the checked gap leaf into the target proof for $a={a}$, $b={b}$; report the gap.",
            ),
            a=_fmt(a),
            b=_fmt(b),
        )
        steps = (
            _step(f"given: preconditions={{P0}}; a={_fmt(a)}, b={_fmt(b)}, domain=positive", "given"),
            _step("goal: ⊢ (a−b)²≥0", "goal"),
            _step("use: proof_assembly", "use"),
            _step("claim: P0 positive parameters and square-gap target are declared", "claim"),
            _step(f"prove_leaf: L_gap inequality_gap value=(a-b)^2={_fmt(gap)} equality=a!=b", "prove_leaf"),
            _step("lemma: L_gap square-gap leaf is recomputable", "lemma"),
            _step("depends_on: L_gap <- {P0}", "depends_on"),
            _step("verified_by: L_gap <- algebra_inequality_gap", "verified_by"),
            _step("assemble: target <- {L_gap}", "assemble"),
            _step(f"check: deps={{L_gap}}; (a-b)^2={_fmt(gap)}; branches_exhaustive=single", "check"),
            _step(f"answer: {_fmt(gap)}", "answer"),
        )
        return self._problem(question=question, steps=steps, answer=_fmt(gap), problem_type=selected_type)
