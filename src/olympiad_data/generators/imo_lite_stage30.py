"""Stage 30 IMO-lite certified proof assembly generators.

These traces are intentionally compact: training text gets proof-leaf handles,
dependency edges, and certificate references, but not solver transcripts.
Certification is owned by the existing exact domain oracles and proof graph.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.olympiad_capstone import crt_merge_lines, draw_compatible_crt_pair
from olympiad_data.generators.registry import GeneratorRegistry

__all__: list[str] = []


_BORDERS = (0, 1, 2, 9, 10, 11, 24, 25, 99, 100, 101, 999, 1_000)
_POS_BORDERS = (1, 2, 3, 9, 10, 11, 24, 25, 99, 100, 101, 999, 1_000)


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _fmt(value: int) -> str:
    return f"{value:,}"


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


_STAGE30_VARIANTS: dict[str, tuple[str, ...]] = {
    "30.1": ("edge", "zero_intercept", "unit_slope", "target_one", "large_boundary", "zero_slope", "medium_value", "constant_shift"),
    "30.2": ("edge", "equality", "near_equal", "large_gap", "unit_boundary", "square_border", "medium_gap", "positive_domain"),
    "30.3": ("edge", "two_point_domain", "three_point_domain", "four_point_domain", "interval_domain", "finite_witness", "codomain_boundary", "zero_witness"),
    "30.4": ("edge", "axis_aligned", "unit_step", "large_boundary", "pythagorean", "vertical_boundary", "medium_vector", "zero_delta"),
    "30.5": ("edge", "noncoprime_compatible", "coprime_pair", "shared_factor", "large_modulus", "unit_residue", "boundary_modulus", "constructive_witness"),
    "30.6": ("edge", "cycle_graph", "large_even", "degree_one", "degree_three", "boundary_vertices", "medium_regular", "handshake_count"),
    "30.7": ("edge", "geometry_first", "crt_handoff", "large_distance", "axis_mixed", "boundary_moduli", "positive_domain", "two_leaf_close"),
    "30.8": ("edge", "equality_gap", "large_distance", "three_leaf_close", "crt_dependency", "positive_boundary", "mixed_object", "inequality_handoff"),
    "30.9": ("edge", "nonresidue_three", "nonresidue_five", "nonresidue_six", "modulus_boundary", "assumption_branch", "residue_table", "contradiction_close"),
    "30.10": ("edge", "small_radius", "large_radius", "boundary_distance", "line_to_circle", "precondition_guard", "integer_radius", "construction_witness"),
    "30.11": ("edge", "nondegenerate_repair", "cyclic_repair", "missing_precondition", "theorem_use", "inserted_lemma", "dependency_guard", "repair_before_use"),
    "30.12": ("edge", "full_mixed_core", "large_distance", "crt_leaf", "inequality_leaf", "parity_branch", "four_leaf_close", "boundary_bundle"),
}

_STAGE30_FOCUS: dict[str, str] = {
    "core": "core proof object",
    "edge": "edge-case proof object",
    "zero_intercept": "zero-intercept affine leaf",
    "unit_slope": "unit-slope affine leaf",
    "target_one": "target-one affine leaf",
    "large_boundary": "large magnitude boundary",
    "zero_slope": "zero-slope affine leaf",
    "medium_value": "medium-size exact value",
    "constant_shift": "constant-shift affine leaf",
    "equality": "equality case",
    "near_equal": "near-equality boundary",
    "large_gap": "large nonnegative-square gap",
    "unit_boundary": "unit boundary",
    "square_border": "square-number boundary",
    "medium_gap": "medium gap",
    "positive_domain": "positive-domain precondition",
    "two_point_domain": "two-point finite domain",
    "three_point_domain": "three-point finite domain",
    "four_point_domain": "four-point finite domain",
    "interval_domain": "finite interval domain",
    "finite_witness": "finite witness set",
    "codomain_boundary": "codomain boundary",
    "zero_witness": "zero witness",
    "axis_aligned": "axis-aligned vector",
    "unit_step": "unit coordinate step",
    "pythagorean": "Pythagorean vector",
    "vertical_boundary": "vertical boundary vector",
    "medium_vector": "medium coordinate vector",
    "zero_delta": "zero coordinate difference",
    "noncoprime_compatible": "non-coprime compatible CRT pair",
    "coprime_pair": "coprime CRT pair",
    "shared_factor": "shared-factor CRT pair",
    "large_modulus": "large modulus boundary",
    "unit_residue": "unit residue",
    "boundary_modulus": "boundary modulus",
    "constructive_witness": "constructive witness",
    "cycle_graph": "cycle-graph count",
    "large_even": "large even vertex count",
    "degree_one": "degree-one regular graph",
    "degree_three": "degree-three regular graph",
    "boundary_vertices": "boundary vertex count",
    "medium_regular": "medium regular graph",
    "handshake_count": "handshake count",
    "geometry_first": "geometry-first handoff",
    "crt_handoff": "CRT handoff",
    "large_distance": "large distance leaf",
    "axis_mixed": "axis mixed object",
    "boundary_moduli": "boundary moduli",
    "two_leaf_close": "two-leaf close",
    "equality_gap": "equality gap",
    "three_leaf_close": "three-leaf close",
    "crt_dependency": "CRT dependency",
    "positive_boundary": "positive boundary",
    "mixed_object": "mixed-domain object",
    "inequality_handoff": "inequality handoff",
    "nonresidue_three": "nonresidue target three",
    "nonresidue_five": "nonresidue target five",
    "nonresidue_six": "nonresidue target six",
    "modulus_boundary": "modulus boundary",
    "assumption_branch": "assumption branch",
    "residue_table": "residue table",
    "contradiction_close": "contradiction close",
    "small_radius": "small-radius construction",
    "large_radius": "large-radius construction",
    "boundary_distance": "boundary-distance construction",
    "line_to_circle": "line-to-circle construction",
    "precondition_guard": "precondition guard",
    "integer_radius": "integer radius",
    "construction_witness": "construction witness",
    "nondegenerate_repair": "nondegenerate repair",
    "cyclic_repair": "cyclic repair",
    "missing_precondition": "missing precondition",
    "theorem_use": "theorem use",
    "inserted_lemma": "inserted lemma",
    "dependency_guard": "dependency guard",
    "repair_before_use": "repair before use",
    "full_mixed_core": "full mixed proof object",
    "crt_leaf": "CRT leaf",
    "inequality_leaf": "inequality leaf",
    "parity_branch": "parity branch",
    "four_leaf_close": "four-leaf close",
    "boundary_bundle": "boundary bundle",
}


def _variant(spec: "_Spec", selected: str) -> str:
    return "core" if selected == spec.problem_type else selected


def _stage30_question(rng: random.Random, title: str, sentence: str, variant: str) -> str:
    """Compact frame bank for fixed-content IMO-lite assembly substages.

    `sentence` must carry the concrete numeric givens the trace/answer are
    computed from (caller's responsibility). Every phrasing variant below
    embeds `{sentence}` so the question always states the data — only the
    surrounding phrasing varies, never whether the data is present."""
    lowered = sentence[0].lower() + sentence[1:]
    focus = _STAGE30_FOCUS.get(variant, variant.replace("_", " "))
    return _question(
        rng,
        (
            "{sentence} Use the {focus}.",
            "{title}: {lowered} Use the {focus}.",
            "For {title}, {lowered} Treat it as a {focus}.",
            "Assemble {title} for the {focus}. {sentence}",
            "Certify the {focus} in {title}. {sentence}",
            "Close the {focus} using the {title} leaf graph. {sentence}",
            "{title}: build the proof graph for the {focus}. {sentence}",
            "Use {title} to verify the {focus}. {sentence}",
            "Check the {focus} before accepting {title}. {sentence}",
            "Return the certified assembly for the {focus} in {title}. {sentence}",
        ),
        sentence=sentence,
        title=title,
        lowered=lowered,
        focus=focus,
    )


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    domain: Domain
    problem_type: str
    builder: Callable[["_Spec", str, random.Random], Problem]


class _Stage30Base(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return self._spec.domain

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_STAGE30_VARIANTS[self._spec.stage]]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits=None,
        min_digits=None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        if selected not in self.problem_types:
            raise ValueError(
                f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}"
            )
        return self._spec.builder(self._spec, selected, rng)


def _problem(
    *,
    spec: _Spec,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    problem_type: str,
    numeric_answer: float | None = None,
) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=spec.stage,
        domain=spec.domain,
        problem_type=problem_type,
        difficulty=1.0,
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
    )


def _edge_or_random(
    rng: random.Random,
    selected: str,
    *,
    edge_values: tuple[int, ...] = _BORDERS,
    low: int = 2,
    high: int = 80,
) -> int:
    return rng.choice(edge_values) if selected == "edge" else rng.randint(low, high)


def _single_domain_builder(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    variant = _variant(spec, selected)
    if spec.stage == "30.1":
        slope = _edge_or_random(rng, "edge" if variant in {"edge", "large_boundary"} else "core", edge_values=(1, 9, 10, 99, 100, 999), low=2, high=40)
        intercept = _edge_or_random(rng, "edge" if variant in {"edge", "large_boundary"} else "core", low=0, high=50)
        target = _edge_or_random(rng, "edge" if variant in {"edge", "large_boundary"} else "core", edge_values=_POS_BORDERS, low=2, high=40)
        if variant == "zero_intercept":
            intercept = 0
        elif variant == "unit_slope":
            slope = 1
        elif variant == "target_one":
            target = 1
        elif variant == "zero_slope":
            slope = 0
        elif variant == "constant_shift":
            intercept = rng.choice((10, 25, 100))
        elif variant == "medium_value":
            slope, intercept, target = rng.choice(((7, 11, 12), (8, 16, 14), (12, 25, 9)))
        # Honest 2-leaf assembly (2026-07-20 C3Redesign uplift): the answer is
        # f(p)+f(q) for TWO distinct affine evaluations. L_p and L_q are genuinely
        # different, independently-recomputed load-bearing leaves (different
        # inputs to the affine map); the oracle reconstructs the answer as
        # f(p)+f(q) from the two recomputed values, so tampering either drops the
        # cert. Two genuine leaves + valid DAG -> honest C3.
        p = target
        q = _edge_or_random(rng, "edge" if variant in {"edge", "large_boundary"} else "core", edge_values=_POS_BORDERS, low=2, high=40)
        if q == p:
            q = p + 1
        value_p = slope * p + intercept
        value_q = slope * q + intercept
        total = value_p + value_q
        answer = _fmt(total)
        steps = (
            _step(f"given: preconditions={{P0}}; f(x)={_fmt(slope)}x+{_fmt(intercept)}; p={_fmt(p)}; q={_fmt(q)}", "given"),
            _step("goal: assemble f(p)+f(q) <- {L_p,L_q}", "goal"),
            _step(f"route: {spec.problem_type}", "route"),
            _step(f"claim: P0 f(x)={_fmt(slope)}x+{_fmt(intercept)}; p={_fmt(p)}; q={_fmt(q)}", "claim"),
            _step(f"lemma: L_p affine_value f({_fmt(p)})", "lemma"),
            _step("depends_on: L_p <- {P0}", "depends_on"),
            _step(f"prove_leaf: L_p affine_value f(x)={_fmt(slope)}x+{_fmt(intercept)} target={_fmt(p)} value={_fmt(value_p)}", "prove_leaf"),
            _step("verified_by: L_p <- algebra_affine_value", "verified_by"),
            _step(f"lemma: L_q affine_value f({_fmt(q)})", "lemma"),
            _step("depends_on: L_q <- {P0}", "depends_on"),
            _step(f"prove_leaf: L_q affine_value f(x)={_fmt(slope)}x+{_fmt(intercept)} target={_fmt(q)} value={_fmt(value_q)}", "prove_leaf"),
            _step("verified_by: L_q <- algebra_affine_value_second", "verified_by"),
            _step("assemble: target <- {L_p,L_q}", "assemble"),
            _step(f"check: f(p)+f(q)={_fmt(value_p)}+{_fmt(value_q)}={_fmt(total)}", "check"),
            _step("check: deps={L_p,L_q}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_question(
                rng,
                (
                    "Assemble f({p})+f({q}) when f(x)={slope}x+{intercept}.",
                    "Build the two affine proof leaves and sum them for f(x)={slope}x+{intercept}, p={p}, q={q}.",
                    "Verify f({p}) and f({q}) with slope {slope}, intercept {intercept}, then assemble the total.",
                    "Close the exact affine-value assembly for f({p})+f({q}) with f(x)={slope}x+{intercept}.",
                    "Use the proof graph to certify f({p})+f({q}) for f(x)={slope}x+{intercept}.",
                    "Assemble the two affine dependency leaves at p={p} and q={q} for f(x)={slope}x+{intercept}.",
                    "Check both declared affine values of f(x)={slope}x+{intercept} before accepting f({p})+f({q}).",
                    "Return the certified two-leaf algebra assembly for f(x)={slope}x+{intercept} at p={p}, q={q}.",
                    "Assemble the {focus} for f({p})+f({q}) with f(x)={slope}x+{intercept}.",
                    "Certify the {focus} for f(x)={slope}x+{intercept} using the two affine leaves at p={p}, q={q}.",
                    "Close the algebra proof graph for the {focus}: f(x)={slope}x+{intercept}, p={p}, q={q}.",
                    "Verify the {focus} before accepting f({p})+f({q}) for f(x)={slope}x+{intercept}.",
                ),
                slope=_fmt(slope),
                intercept=_fmt(intercept),
                p=_fmt(p),
                q=_fmt(q),
                focus=_STAGE30_FOCUS.get(variant, variant.replace("_", " ")),
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
            numeric_answer=float(total),
        )

    if spec.stage == "30.2":
        a = abs(_edge_or_random(rng, "edge" if variant in {"edge", "square_border"} else "core", edge_values=_POS_BORDERS, low=2, high=80))
        b = abs(_edge_or_random(rng, "edge" if variant in {"edge", "square_border"} else "core", edge_values=(1, 2, 10, 100), low=1, high=30))
        if variant == "equality":
            a = b = rng.choice((1, 10, 25, 100))
        elif variant == "near_equal":
            a = rng.choice((9, 10, 99, 100))
            b = a + 1
        elif variant == "large_gap":
            a, b = rng.choice(((100, 1), (999, 10), (1_000, 11)))
        elif variant == "unit_boundary":
            a, b = 1, rng.choice((1, 2))
        elif variant == "medium_gap":
            a, b = rng.choice(((24, 10), (25, 11), (80, 30)))
        gap = (a - b) * (a - b)
        prod = 2 * a * b
        total = a * a + b * b
        equality = "a=b" if a == b else "a!=b"
        # Honest 2-leaf assembly (2026-07-20 C3Redesign uplift): the AM-GM
        # identity a^2+b^2 = (a-b)^2 + 2ab. Two GENUINELY-DIFFERENT
        # independently-recomputed load-bearing leaves: L_gap=(a-b)^2 (squared
        # difference) and L_prod=2ab (double product). The oracle reconstructs
        # the answer a^2+b^2 as gap+prod from the two recomputed values, so
        # tampering either leaf drops the cert. Two genuine leaves -> honest C3.
        answer = _fmt(total)
        steps = (
            _step(f"given: preconditions={{P0}}; a={_fmt(a)}, b={_fmt(b)}, domain=positive", "given"),
            _step("goal: assemble a^2+b^2 <- {L_gap,L_prod}", "goal"),
            _step(f"route: {spec.problem_type}", "route"),
            _step("claim: P0 exact positive-domain ledger", "claim"),
            _step("lemma: L_gap (a-b)^2", "lemma"),
            _step("depends_on: L_gap <- {P0}", "depends_on"),
            _step(f"prove_leaf: L_gap inequality_gap value=(a-b)^2={_fmt(gap)} equality={equality}", "prove_leaf"),
            _step("verified_by: L_gap <- algebra_inequality_gap", "verified_by"),
            _step("lemma: L_prod 2ab", "lemma"),
            _step("depends_on: L_prod <- {P0}", "depends_on"),
            _step(f"prove_leaf: L_prod product_double value=2ab={_fmt(prod)} factors a={_fmt(a)} b={_fmt(b)}", "prove_leaf"),
            _step("verified_by: L_prod <- algebra_product_double", "verified_by"),
            _step("assemble: target <- {L_gap,L_prod}", "assemble"),
            _step(f"check: a^2+b^2=(a-b)^2+2ab={_fmt(gap)}+{_fmt(prod)}={_fmt(total)}", "check"),
            _step("check: deps={L_gap,L_prod}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_stage30_question(
                rng, spec.title, f"Assemble a^2+b^2 = (a-b)^2 + 2ab with a={_fmt(a)}, b={_fmt(b)}.", variant
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
            numeric_answer=float(total),
        )

    if spec.stage == "30.3":
        if variant in {"two_point_domain", "edge"}:
            domain_values = (0, 1)
        elif variant in {"four_point_domain", "interval_domain", "codomain_boundary"}:
            domain_values = (0, 1, 2, 3)
        else:
            domain_values = (0, 1, 2)
        # 2026-07-20 CollapseFix: sample the linear FE candidate f(x)=s*x+i so the
        # exhausted finite-domain image varies (was frozen f(x)=2x+1 -> constant
        # 'proof assembled'). fe_semantics recomputes the candidate on the
        # witnesses; the image list over the (variant-driven) domain is the
        # deliverable. Answer-line/symbolic consistency guards a tampered image.
        s = rng.choice((5, 6)) if variant == "edge" else rng.choice((2, 3, 4, 5))
        i = rng.choice((9, 10)) if variant == "edge" else rng.choice((1, 2, 3, 5, 7))
        codomain_values = tuple(s * x + i for x in domain_values)
        witness_text = ",".join(str(x) for x in domain_values)
        substitute_text = f"{domain_values[0]}..{domain_values[-1]}" if tuple(range(domain_values[0], domain_values[-1] + 1)) == domain_values else witness_text
        codomain_set = "{" + ",".join(str(v) for v in sorted(set(codomain_values))) + "}"
        answer = "[" + ",".join(str(v) for v in codomain_values) + "]"
        witness_checks = tuple(
            _step(f"check: witness x={x}; f(x)={s * x + i}", "check")
            for x in domain_values
        )
        steps = (
            _step(f"given: preconditions={{P0}}; domain finite={{{witness_text}}}; codomain finite={codomain_set}", "given"),
            _step("goal: recompute the finite functional-equation candidate leaf", "goal"),
            _step(f"route: {spec.problem_type}", "route"),
            _step(f"domain: finite={{{witness_text}}}", "domain"),
            _step(f"codomain: finite={codomain_set}", "codomain"),
            _step(f"claim: P0 domain={{{witness_text}}}; codomain={codomain_set}", "claim"),
            _step(f"prove_leaf: fe_candidate candidate=f(x)={s}x+{i} equation=f(x)={s}x+{i} witness_set={{{witness_text}}} boundary=exhaustive_finite_domain", "prove_leaf"),
            _step(f"substitute: x={substitute_text}; depends={{P0}}", "substitute"),
            *witness_checks,
            _step("verified_by: L_fe <- fe_semantics", "verified_by"),
            _step(f"check: final fe_candidate exhausts finite domain {{{witness_text}}}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_stage30_question(
                rng, spec.title,
                # Groundedness fix (2026-07-22): the answer is the image
                # [f(x) for x in domain] of the candidate f(x)=s*x+i, so the
                # candidate MUST be in the question -- stating only the domain
                # left s,i unpinned (same domain -> many images -> forced guess,
                # 84 colliding questions). _stage30_question's contract requires
                # the sentence to carry every numeric given the answer uses.
                f"Recompute the finite-domain image of f(x)={s}x+{i} over domain=({witness_text}).",
                variant,
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
        )

    if spec.stage == "30.4":
        bx = _edge_or_random(rng, "edge" if variant in {"edge", "large_boundary"} else "core", edge_values=(3, 4, 9, 10, 99, 100), low=2, high=40)
        by = _edge_or_random(rng, "edge" if variant in {"edge", "large_boundary"} else "core", edge_values=(0, 1, 4, 10, 99, 100), low=0, high=40)
        cx = _edge_or_random(rng, "edge" if variant in {"edge", "large_boundary"} else "core", edge_values=(1, 5, 12, 15, 99, 100), low=2, high=40)
        cy = _edge_or_random(rng, "edge" if variant in {"edge", "large_boundary"} else "core", edge_values=(0, 2, 8, 10, 99, 100), low=0, high=40)
        if variant == "axis_aligned":
            by, cy = 0, 0
        elif variant == "unit_step":
            bx, by, cx, cy = 1, 1, 2, 1
        elif variant == "pythagorean":
            bx, by = rng.choice(((3, 4), (5, 12), (8, 15)))
            cx, cy = rng.choice(((6, 8), (9, 12), (7, 24)))
        elif variant == "vertical_boundary":
            bx, by, cx, cy = 0, rng.choice((9, 10, 100)), rng.choice((9, 10, 100)), 0
        elif variant == "zero_delta":
            bx, by, cx, cy = rng.choice(((0, 10), (10, 0)))[0], rng.choice(((0, 10), (10, 0)))[1], 0, rng.choice((10, 100))
        ab2 = bx * bx + by * by
        ac2 = cx * cx + cy * cy
        total = ab2 + ac2
        answer = _fmt(total)
        # Honest 2-leaf assembly (2026-07-20 C3Redesign uplift): the answer is
        # AB^2 + AC^2 for TWO distinct coordinate points. L_ab and L_ac are
        # genuinely different, independently-recomputed load-bearing squared
        # distances; the second-distance oracle pins the answer to AB^2+AC^2, so
        # tampering either point/leaf drops the cert. Two genuine leaves -> C3.
        steps = (
            _step(f"given: preconditions={{P0}}; A=(0,0), B=({_fmt(bx)},{_fmt(by)}), C=({_fmt(cx)},{_fmt(cy)})", "given"),
            _step("goal: assemble AB^2+AC^2 <- {L_ab,L_ac}", "goal"),
            _step(f"route: {spec.problem_type}", "route"),
            _step(f"claim: P0 A=(0,0),B=({_fmt(bx)},{_fmt(by)}),C=({_fmt(cx)},{_fmt(cy)}); AB^2={_fmt(bx)}^2+{_fmt(by)}^2; AC^2={_fmt(cx)}^2+{_fmt(cy)}^2", "claim"),
            _step("lemma: L_ab squared-distance AB^2", "lemma"),
            _step("depends_on: L_ab <- {P0}", "depends_on"),
            _step("verified_by: L_ab <- geometry_coordinate_distance", "verified_by"),
            _step("lemma: L_ac squared-distance AC^2", "lemma"),
            _step("depends_on: L_ac <- {P0}", "depends_on"),
            _step("verified_by: L_ac <- geometry_coordinate_distance_second", "verified_by"),
            _step(f"check: AB^2={_fmt(ab2)}", "check"),
            _step(f"check: AC^2={_fmt(ac2)}", "check"),
            _step("assemble: target <- {L_ab,L_ac}", "assemble"),
            _step(f"check: AB^2+AC^2={_fmt(ab2)}+{_fmt(ac2)}={_fmt(total)}", "check"),
            _step("check: deps={L_ab,L_ac}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_stage30_question(
                rng, spec.title, f"Assemble AB^2+AC^2 for A=(0,0), B=({_fmt(bx)},{_fmt(by)}), C=({_fmt(cx)},{_fmt(cy)}).", variant
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
            numeric_answer=float(total),
        )

    if spec.stage == "30.5":
        if variant in {"coprime_pair", "unit_residue"}:
            a, m1, b, m2, residue, modulus = 1, 5, 3, 7, 31, 35
        elif variant in {"large_modulus", "boundary_modulus"}:
            a, m1, b, m2, residue, modulus = 8, 10, 18, 100, 18, 100
        else:
            a, m1, b, m2, residue, modulus = 2, 6, 8, 9, 8, 18
        answer = f"{residue} mod {modulus}"
        import math as _math
        g = _math.gcd(m1, m2)
        gap = b - a
        # Honest 2-leaf assembly (2026-07-20 C3Redesign uplift): a
        # lemma+application. L_compat is the SOLVABILITY lemma (g=gcd(m1,m2)
        # divides b-a) recomputed independently by nt_crt_compatibility; L_nt is
        # the constructed residue recomputed by nt_crt_pair. Genuinely different
        # computations (gcd/divisibility vs residue construction), both
        # load-bearing: the residue answer exists only because the system is
        # compatible. Tampering either leaf drops the cert. Two genuine leaves -> C3.
        steps = (
            _step(f"given: preconditions={{P0}}; x=={a} mod {m1}, x=={b} mod {m2}", "given"),
            _step("goal: assemble x mod lcm <- {L_compat,L_nt}", "goal"),
            _step(f"route: {spec.problem_type}", "route"),
            _step(f"claim: P0 m1={m1},m2={m2}", "claim"),
            _step("lemma: L_compat solvability gcd∣(b-a)", "lemma"),
            _step("depends_on: L_compat <- {P0}", "depends_on"),
            _step(f"prove_leaf: L_compat crt_compatibility gcd={g} residue_gap={gap} divisible=true", "prove_leaf"),
            _step("verified_by: L_compat <- nt_crt_compatibility", "verified_by"),
            _step(f"lemma: L_nt crt x=={residue} mod {modulus}", "lemma"),
            _step("depends_on: L_nt <- {P0}", "depends_on"),
            _step(f"construct: x=={residue} mod {modulus}", "construct"),
            _step("verified_by: L_nt <- nt_crt_pair", "verified_by"),
            _step("assemble: target <- {L_compat,L_nt}", "assemble"),
            _step(f"check: gcd(m1,m2)={g} ∣ (b-a)={gap}; x=={residue} mod {modulus}", "check"),
            _step("check: deps={L_compat,L_nt}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_stage30_question(
                rng, spec.title, f"Assemble the solvability lemma and CRT residue for x=={a} mod {m1}, x=={b} mod {m2}.", variant
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
        )

    vertices = 6 if variant == "edge" else rng.choice((6, 8, 10, 12))
    degree = 2
    if variant == "degree_one":
        vertices, degree = rng.choice((10, 12, 100)), 1
    elif variant == "degree_three":
        vertices, degree = rng.choice((6, 8, 10, 100)), 3
    elif variant == "large_even":
        vertices, degree = rng.choice((100, 1_000)), 2
    elif variant == "boundary_vertices":
        vertices, degree = rng.choice((10, 100)), 2
    comp_degree = vertices - 1 - degree
    edges = vertices * degree // 2
    comp_edges = vertices * comp_degree // 2
    total = vertices * (vertices - 1) // 2
    answer = str(total)
    # Honest 2-leaf assembly (2026-07-20 C3Redesign uplift): the complementary
    # graph partition |E(G)|+|E(complement)|=C(V,2). L_edges (V*d/2) and L_comp
    # (V*(V-1-d)/2) are genuinely different, independently-recomputed
    # load-bearing edge counts (a d-regular graph vs its (V-1-d)-regular
    # complement); the answer C(V,2) is reconstructed as their sum, so tampering
    # either count drops the cert. Two genuine leaves -> honest C3.
    steps = (
        _step(f"given: preconditions={{P0}}; vertices={vertices}, degree={degree}", "given"),
        _step("goal: assemble C(V,2) <- {L_edges,L_comp}", "goal"),
        _step(f"route: {spec.problem_type}", "route"),
        _step(f"claim: P0 vertices={vertices},degree={degree}; complement_degree={comp_degree}", "claim"),
        _step("lemma: L_edges regular_edges V*d/2", "lemma"),
        _step("depends_on: L_edges <- {P0}", "depends_on"),
        _step(f"prove_leaf: L_edges regular_edges vertices={vertices} degree={degree} edges={edges}", "prove_leaf"),
        _step("verified_by: L_edges <- combinatorics_regular_edges", "verified_by"),
        _step("lemma: L_comp complement_edges V*(V-1-d)/2", "lemma"),
        _step("depends_on: L_comp <- {P0}", "depends_on"),
        _step(f"prove_leaf: L_comp complement_edges vertices={vertices} degree={comp_degree} edges={comp_edges}", "prove_leaf"),
        _step("verified_by: L_comp <- combinatorics_complement_edges", "verified_by"),
        _step("assemble: target <- {L_edges,L_comp}", "assemble"),
        _step(f"check: C(V,2)=edges+comp_edges={edges}+{comp_edges}={total}", "check"),
        _step("check: deps={L_edges,L_comp}; branches_exhaustive=single", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    return _problem(
        spec=spec,
        question=_stage30_question(
            rng, spec.title, f"Assemble C(V,2) from the regular graph and its complement for vertices={vertices}, degree={degree}.", variant
        ),
        steps=steps,
        answer=answer,
        problem_type=spec.problem_type,
        numeric_answer=float(total),
    )


def _mixed_builder(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    variant = _variant(spec, selected)
    dx = _edge_or_random(rng, "edge" if variant in {"edge", "large_distance"} else "core", edge_values=(3, 4, 9, 10, 99, 100), low=3, high=40)
    dy = _edge_or_random(rng, "edge" if variant in {"edge", "large_distance"} else "core", edge_values=(4, 10, 99, 100), low=4, high=40)
    if variant == "axis_mixed":
        dy = 0
    elif variant in {"geometry_first", "two_leaf_close"}:
        dx, dy = rng.choice(((3, 4), (5, 12), (8, 15)))
    elif variant in {"positive_boundary", "equality_gap"}:
        dx = dy = rng.choice((9, 10, 25, 100))
    dist2 = dx * dx + dy * dy
    answer = _fmt(dist2)
    # 2026-11-06 (Q-DSL W4): the CRT pair was the constant x==2 mod 6, x==8 mod 9 with an
    # asserted merge, and the question stated neither the pair nor the target. The pair
    # is drawn and stated, the merge is computed, AB^2 is computed and named. To fit the
    # 512-token budget the constant deps check and the gap lemma that restated the gap
    # eval are gone, and the claim no longer restates the congruences.
    ca, m1, cb, m2, _merged, _lcm = draw_compatible_crt_pair(rng)
    crt_lines, _merged, _lcm = crt_merge_lines(ca, m1, cb, m2)
    congruences = f"x=={ca} mod {m1}, x=={cb} mod {m2}"
    common = (
        _step(f"given: preconditions={{P0}}; A=(0,0), B=({_fmt(dx)},{_fmt(dy)}); {congruences}; a={_fmt(abs(dx))}, b={_fmt(abs(dy))}, domain=positive", "given"),
        _step("goal: AB^2 <- assemble certified cross-domain leaves", "goal"),
        _step("recognize: proof_leaf=declared", "recognize"),
        _step(f"claim: P0 A=(0,0),B=({_fmt(dx)},{_fmt(dy)}); AB^2={_fmt(dx)}^2+{_fmt(dy)}^2", "claim"),
        _step("lemma: L_geo AB^2", "lemma"),
        _step("depends_on: L_geo <- {P0}", "depends_on"),
        _step("verified_by: L_geo <- geometry_coordinate_distance", "verified_by"),
        _step("lemma: L_nt crt merge", "lemma"),
        _step("depends_on: L_nt <- {P0}", "depends_on"),
        *crt_lines,
        _step("verified_by: L_nt <- nt_crt_pair", "verified_by"),
    )
    ab2 = _step(f"eval: AB^2={_fmt(dx * dx)}+{_fmt(dy * dy)}={_fmt(dist2)}", "eval")
    data = f"A=(0,0), B=({_fmt(dx)},{_fmt(dy)}), x≡{ca} mod {m1}, x≡{cb} mod {m2}"
    if spec.stage == "30.7":
        steps = common + (
            ab2,
            _step("assemble: target <- {L_geo,L_nt}", "assemble"),
            _step(f"check: AB^2={_fmt(dist2)}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_stage30_question(
                rng, spec.title,
                f"Assemble the geometry and CRT proof for {data}; give AB^2.",
                variant,
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
            numeric_answer=float(dist2),
        )

    gap = (abs(dx) - abs(dy)) * (abs(dx) - abs(dy))
    equality = "a=b" if gap == 0 else "a!=b"
    answer = _fmt(dist2)
    # The gap leaf states its value as before (algebra_inequality_gap recomputes it): with the
    # CRT merge computed, an eval line for (a-b)^2 does not fit the 512-token budget at
    # the three-digit edge coordinates. 30.12 (one-digit a, b) keeps its gap eval.
    steps = common + (
        _step(f"prove_leaf: L_gap inequality_gap value=(a-b)^2={_fmt(gap)} equality={equality}", "prove_leaf"),
        _step("depends_on: L_gap <- {P0}", "depends_on"),
        _step("verified_by: L_gap <- algebra_inequality_gap", "verified_by"),
        ab2,
        _step("assemble: target <- {L_geo,L_nt,L_gap}", "assemble"),
        _step(f"check: AB^2={_fmt(dist2)}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    return _problem(
        spec=spec,
        question=_stage30_question(
            rng, spec.title,
            # a=|x_B| and b=|y_B| in every draw, so the question states B only.
            f"Assemble the three-domain proof for {data}; give AB^2.",
            variant,
        ),
        steps=steps,
        answer=answer,
        problem_type=spec.problem_type,
    )


def _special_builder(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    variant = _variant(spec, selected)
    if spec.stage == "30.9":
        # 2026-07-20 CollapseFix: sample the modulus M and a non-residue target T
        # so the refuted congruence x^2==T mod M and the square-residue table
        # vary (was frozen x^2==T mod 7 -> constant 'contradiction assembled').
        # The routed deliverable is |QR(M)|, the count of quadratic residues mod
        # M (a real sub-computation of the refutation); numeric_answer guards it.
        # Named nonresidue_* variants keep their mod-7 targets; other lanes
        # sample M so the answer genuinely varies. Genuine 2-leaf C3 preserved.
        if variant == "nonresidue_three":
            modulus, target = 7, 3
        elif variant == "nonresidue_five":
            modulus, target = 7, 5
        elif variant == "nonresidue_six":
            modulus, target = 7, 6
        else:
            modulus = 5 if variant == "edge" else rng.choice((5, 7, 11, 13))
            squares0 = sorted({(x * x) % modulus for x in range(modulus)})
            target = rng.choice([t for t in range(modulus) if t not in squares0])
        squares = sorted({(x * x) % modulus for x in range(modulus)})
        qr_count = len(squares)
        residues_str = "{" + ",".join(str(r) for r in squares) + "}"
        cover_str = "{" + ",".join(str(r) for r in range(modulus)) + "}"
        answer = str(qr_count)
        steps = (
            _step(f"given: preconditions={{P0,H}}; P0:x integer; H:x^2=={target} mod {modulus}", "given"),
            _step("goal: assemble contradiction <- {L_cases,L_qr}", "goal"),
            _step("recognize: proof_leaf=declared", "recognize"),
            _step("claim: P0 x:Int", "claim"),
            _step(f"claim: H x^2=={target} mod {modulus}", "claim"),
            _step(f"branch: x mod {modulus} in {cover_str}", "branch"),
            _step(f"lemma: L_cases residue classes modulo {modulus} cover every integer", "lemma"),
            _step("depends_on: L_cases <- {P0}", "depends_on"),
            _step(f"branch_exhaustive: modulus={modulus}; residues={cover_str}", "branch_exhaustive"),
            _step(f"verified_by: L_cases <- branch_exhaustive:modulus={modulus},residues={cover_str}", "verified_by"),
            _step("lemma: L_qr quadratic-residue refuted", "lemma"),
            _step("depends_on: L_qr <- {H,L_cases}", "depends_on"),
            _step(f"check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; modulus={modulus}; target={target}; residues={residues_str}", "check"),
            _step("verified_by: L_qr <- nt_quadratic_residue_contradiction", "verified_by"),
            _step("assemble: contradiction <- {L_cases,L_qr}", "assemble"),
            _step(f"check: deps={{L_cases,L_qr}}; |QR({modulus})|={qr_count}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_stage30_question(
                rng, spec.title, f"Refute x^2=={target} mod {modulus} via exhaustive quadratic residues and count them.", variant
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
            numeric_answer=float(qr_count),
        )

    if spec.stage == "30.10":
        # 2026-07-20 CollapseFix: the else-branch froze (R,d)=(6,3) for 6 of 9
        # variants -> answer "6" at 68.5% (guessable under 10x answer weighting).
        # image_radius=R^2/(2d) is a genuine construction value that varies with
        # (R,d); the parameter space was just narrow. Give each variant a distinct
        # (R,d) with R^2 exactly divisible by 2d so the witness stays exact-integer
        # (cert recomputes it) and the answer varies. numeric_answer guards a tamper.
        _RD: dict[str, tuple[int, int]] = {
            "core": (6, 3),               # 6
            "edge": (12, 8),              # 9
            "small_radius": (2, 1),       # 2
            "large_radius": (100, 50),    # 100
            "boundary_distance": (10, 5), # 10
            "line_to_circle": (8, 2),     # 16
            "precondition_guard": (14, 7),# 14
            "integer_radius": (6, 1),     # 18
            "construction_witness": (20, 8),  # 25
        }
        radius, distance = _RD.get(variant, (6, 3))
        assert (radius * radius) % (2 * distance) == 0, (variant, radius, distance)
        image_radius = radius * radius // (2 * distance)
        answer = str(image_radius)
        steps = (
            _step(f"given: inversion(O,R={radius}), line l with dist(O,l)={distance}", "given"),
            _step("goal: recompute R^2/(2d) construction witness", "goal"),
            _step(f"route: {spec.problem_type}", "route"),
            _step(f"claim: P0 inversion(O,R={radius}); dist(O,l)={distance}", "claim"),
            _step("gate: O notin line(l)", "gate"),
            _step(f"lemma: L_construct inversion R^2/(2d)={radius}^2/(2·{distance})={image_radius}", "lemma"),
            _step("depends_on: L_construct <- {P0}", "depends_on"),
            _step(f"derive_property: equation=R^2/(2d)={image_radius}", "derive_property"),
            _step("verified_by: L_construct <- geometry_inversion_formula", "verified_by"),
            _step(f"check: final image_radius={image_radius}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_stage30_question(
                rng,
                spec.title,
                f"Recompute the construction-heavy inversion witness for inversion(O,R={radius}), dist(O,l)={distance}.",
                variant,
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
            numeric_answer=float(image_radius),
        )

    if spec.stage == "30.11":
        # 2026-07-22 TokenBudget redesign: the "edge" variant used to scale
        # coordinates up to 1,000 and every variant carried an unused D
        # coordinate + duplicated "cyclic=true"/"A=(0,0),B=..." narration on
        # both the given: and claim: lines. That pushed worst-case traces to
        # ~531 formatted tokens against a 512 ceiling (target <|A|> gets
        # amputated past it). None of that trimmed content is load-bearing:
        # geometry_triangle_area only reads the `prove_leaf: ... bx=.. cy=..
        # area2=..` line, and theorem_dependency_repair only reads the
        # precondition_check/apply_theorem/repair-leaf lines -- D and the
        # duplicated coordinate narration are pure noise. Same 2-leaf C3
        # surface (geometry_triangle_area + theorem_dependency_repair), same
        # repair-before-use ordering, just no unused text and small magnitudes
        # everywhere. "edge" now samples the boundary of the SAME small
        # single-digit domain (1 or 9) instead of scaling up to 1,000: area2>0
        # nondegeneracy is exactly as true at bx=1 as at bx=1,000, so small
        # numbers carry the identical signal for free.
        if variant == "edge":
            bx = rng.choice((1, 9))
            cy = rng.choice((1, 9))
        else:
            bx = rng.randint(1, 9)
            cy = rng.randint(1, 9)
        area2 = bx * cy
        answer = str(area2)
        # Honest 2-leaf assembly (2026-07-20 C3Redesign uplift, preserved): a
        # lemma+application. L_area is the nondegeneracy WITNESS (area2=|bx*cy|>0,
        # recomputed independently by geometry_triangle_area); L_repair is the
        # repair-before-use leaf (theorem_dependency_repair) that applies
        # cyclic_opposite_angles only AFTER the missing nondegenerate
        # precondition is supplied. Genuinely different computations
        # (coordinate area vs structural repair ordering), both load-bearing:
        # a wrong area2 or a broken repair drops the cert. Two genuine leaves
        # -> honest C3.
        steps = (
            _step(f"given: preconditions={{P0}}; A=(0,0), B=({bx},0), C=(0,{cy}); nondegenerate=absent", "given"),
            _step("goal: assemble nondegenerate proof <- {L_area,L_repair}", "goal"),
            _step(f"route: {spec.problem_type}", "route"),
            _step("claim: P0 cyclic(ABCD)", "claim"),
            _step("lemma: L_area nondegenerate area witness", "lemma"),
            _step("depends_on: L_area <- {P0}", "depends_on"),
            _step(f"prove_leaf: L_area triangle_area2 bx={bx} cy={cy} area2={area2}", "prove_leaf"),
            _step("verified_by: L_area <- geometry_triangle_area", "verified_by"),
            _step("claim: R_non repair_leaf supplies={nondegenerate}", "claim"),
            _step(f"derive_property: R_non nondegenerate from area2={bx}*{cy}={area2}", "derive_property"),
            _step("precondition_check: id=PC theorem=cyclic_opposite_angles required={cyclic,nondegenerate} known={cyclic} repair_leaf=R_non", "precondition_check"),
            _step("apply_theorem: theorem=cyclic_opposite_angles check=PC", "apply_theorem"),
            _step("lemma: L_repair apply cyclic_opposite_angles after R_non", "lemma"),
            _step("depends_on: L_repair <- {P0,R_non}", "depends_on"),
            _step("verified_by: L_repair <- theorem_dependency_repair", "verified_by"),
            _step("assemble: target <- {L_area,L_repair}", "assemble"),
            _step(f"check: area2={bx}*{cy}={area2}", "check"),
            # This line is NOT decorative: the "route:" (canonical trace_dsl)
            # grammar has no recognize:/strategy: line, so strategy.py's generic
            # proof-assembly validator never fires. Without this line, stripping
            # the whole `assemble:` step goes undetected (proof_graph only
            # requires assemble: citations when assemble: is present). This
            # `check: deps={...}` line is the only cross-check that catches that:
            # proof_graph._graph_errors refutes when checked_deps != assembled.
            _step("check: deps={L_area,L_repair}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            spec=spec,
            question=_stage30_question(
                rng,
                spec.title,
                f"Assemble the area2 nondegeneracy witness and the cyclic-theorem repair for A=(0,0), B=({bx},0), C=(0,{cy}).",
                variant,
            ),
            steps=steps,
            answer=answer,
            problem_type=spec.problem_type,
            numeric_answer=float(area2),
        )

    # 2026-07-22 TokenBudget redesign: every variant used to sample dx,dy up
    # to (99,100)/(100,99) and hardcode a large-modulus CRT pair (mod 6, mod
    # 9 -> merged mod 18), plus a decorative branch_exhaustive leaf (L_cases)
    # that nothing else in the trace ever depends_on -- it earned no
    # certification credit (proof_graph's honest-C3 gate only counts a branch
    # leaf when something consumes it) while still costing ~4 lines of tokens.
    # That combination pushed every problem_type's worst-case formatted trace
    # to 532-546 tokens against the 512 ceiling. None of the three REAL leaves
    # need large numbers: geometry_coordinate_distance only recomputes
    # dx^2+dy^2, nt_crt_pair only needs m1,m2>1 with a compatible residue gap,
    # and algebra_inequality_gap only needs a,b>0. Single-digit
    # coordinates/moduli carry identical proof content at a fraction of the
    # token cost, and dropping the decorative branch removes noise instead of
    # theater. Same 3-genuine-leaf C3 surface (geometry_coordinate_distance +
    # nt_crt_pair + algebra_inequality_gap), same dependency/assemble shape.
    if variant in {"large_distance", "boundary_bundle"}:
        dx, dy = rng.choice(((7, 9), (8, 9), (9, 9), (6, 9), (9, 8), (9, 6)))
        a, b = 9, 1
    elif variant == "edge":
        dx, dy = rng.choice(((1, 2), (2, 1), (8, 9), (9, 8)))
        a, b = 1, 1
    elif variant == "inequality_leaf":
        dx, dy = rng.randint(2, 9), rng.randint(2, 9)
        a, b = 5, 5
    else:
        dx, dy = rng.randint(2, 9), rng.randint(2, 9)
        a, b = rng.randint(1, 9), rng.randint(1, 9)
    dist2 = dx * dx + dy * dy
    gap = (a - b) * (a - b)
    equality = "a=b" if gap == 0 else "a!=b"
    answer = _fmt(dist2)
    # 2026-11-06 (Q-DSL W4): the CRT pair was the constant x==1 mod 2, x==2 mod 3 with an
    # asserted merge, unstated in the question; it is drawn, stated and computed now.
    ca, m1, cb, m2, _merged, _lcm = draw_compatible_crt_pair(rng)
    crt_lines, _merged, _lcm = crt_merge_lines(ca, m1, cb, m2)
    steps = (
        _step(f"given: preconditions={{P0,H}}; A=(0,0), B=({dx},{dy}); x=={ca} mod {m1}, x=={cb} mod {m2}; a={a}, b={b}, domain=positive", "given"),
        _step("goal: AB^2 <- assemble {L_geo,L_nt,L_gap}", "goal"),
        _step("recognize: proof_leaf=declared", "recognize"),
        _step(f"claim: P0 A=(0,0),B=({dx},{dy}); AB^2={dx}^2+{dy}^2", "claim"),
        _step("lemma: L_geo AB^2", "lemma"),
        _step("depends_on: L_geo <- {P0}", "depends_on"),
        _step("verified_by: L_geo <- geometry_coordinate_distance", "verified_by"),
        _step("lemma: L_nt crt merge", "lemma"),
        _step("depends_on: L_nt <- {P0}", "depends_on"),
        *crt_lines,
        _step("verified_by: L_nt <- nt_crt_pair", "verified_by"),
        _step(f"eval: (a-b)^2=({a}-{b})^2={gap}", "eval"),
        _step(f"prove_leaf: L_gap inequality_gap value=(a-b)^2={gap} equality={equality}", "prove_leaf"),
        _step("depends_on: L_gap <- {P0}", "depends_on"),
        _step("verified_by: L_gap <- algebra_inequality_gap", "verified_by"),
        _step(f"eval: AB^2={dx * dx}+{dy * dy}={dist2}", "eval"),
        _step("assemble: target <- {L_geo,L_nt,L_gap}", "assemble"),
        _step(f"check: AB^2={dist2}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    return _problem(
        spec=spec,
        question=_stage30_question(
            rng,
            spec.title,
            f"Assemble the mixed proof for A=(0,0), B=({dx},{dy}), x≡{ca} mod {m1}, x≡{cb} mod {m2}, "
            f"a={a}, b={b}; give AB^2.",
            variant,
        ),
        steps=steps,
        answer=answer,
        problem_type=spec.problem_type,
        numeric_answer=float(dist2),
    )


_SPECS = (
    _Spec("30.1", "imo_lite_algebra_30_1", "ImoLiteAlgebraGenerator", "IMO-Lite Algebra", Domain.ALGEBRA, "imo_lite_algebra_proof", _single_domain_builder),
    _Spec("30.2", "imo_lite_inequality_30_2", "ImoLiteInequalityGenerator", "IMO-Lite Inequality", Domain.ALGEBRA, "imo_lite_inequality_proof", _single_domain_builder),
    _Spec("30.3", "imo_lite_fe_30_3", "ImoLiteFunctionalEquationGenerator", "IMO-Lite Functional Equation", Domain.ALGEBRA, "imo_lite_fe_proof", _single_domain_builder),
    _Spec("30.4", "imo_lite_geometry_30_4", "ImoLiteGeometryGenerator", "IMO-Lite Geometry", Domain.GEOMETRY, "imo_lite_geometry_proof", _single_domain_builder),
    _Spec("30.5", "imo_lite_number_theory_30_5", "ImoLiteNumberTheoryGenerator", "IMO-Lite Number Theory", Domain.NUMBER_THEORY, "imo_lite_number_theory_proof", _single_domain_builder),
    _Spec("30.6", "imo_lite_combinatorics_30_6", "ImoLiteCombinatoricsGenerator", "IMO-Lite Combinatorics", Domain.COMBINATORICS, "imo_lite_combinatorics_proof", _single_domain_builder),
    _Spec("30.7", "imo_lite_two_domain_30_7", "ImoLiteTwoDomainGenerator", "IMO-Lite Two-Domain", Domain.COMPETITION, "imo_lite_two_domain_proof", _mixed_builder),
    _Spec("30.8", "imo_lite_three_domain_30_8", "ImoLiteThreeDomainGenerator", "IMO-Lite Three-Domain", Domain.COMPETITION, "imo_lite_three_domain_proof", _mixed_builder),
    _Spec("30.9", "imo_lite_contradiction_30_9", "ImoLiteContradictionGenerator", "IMO-Lite Contradiction", Domain.NUMBER_THEORY, "imo_lite_contradiction_proof", _special_builder),
    _Spec("30.10", "imo_lite_construction_30_10", "ImoLiteConstructionGenerator", "IMO-Lite Construction", Domain.GEOMETRY, "imo_lite_construction_proof", _special_builder),
    _Spec("30.11", "imo_lite_proof_repair_30_11", "ImoLiteProofRepairGenerator", "IMO-Lite Proof Repair", Domain.COMPETITION, "imo_lite_proof_repair", _special_builder),
    _Spec("30.12", "imo_lite_full_mixed_30_12", "ImoLiteFullMixedGenerator", "IMO-Lite Full Mixed Trace", Domain.COMPETITION, "imo_lite_full_mixed_trace", _special_builder),
)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_Stage30Base,),
        {
            "__module__": __name__,
            "_spec": spec,
            "__doc__": f"Generator for {spec.stage}: {spec.title}.",
        },
    )
    globals()[spec.class_name] = GeneratorRegistry.register(spec.registry)(cls)
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
