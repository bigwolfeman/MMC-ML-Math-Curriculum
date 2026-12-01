"""Wave B3 proof-machinery generators: GEO (27) foundation substages.

Finishes the Stage-27 GEO band on top of the six exact-integer geometry
predicate ops already added to ``certification/oracles/verified_goal.py``
(``concyclic_det``, ``directed_angle_eq``, ``tangent_line_circle``,
``ratio_product_one``, ``cross_ratio_eq``, ``similar_orientation``) plus the
general-purpose exact ops already in that same op table (``det_zero``,
``dot_zero``, ``circle_membership``, ``distance2``, ``midpoint_num``,
``ratio_equal``, ``nonzero``, ``positive``, ``compare_ge``, ``eq``). No new
verifier op is introduced here -- every generator below is ground-truthed
against ``tests/certification/test_stage27_geometry_verified_goal.py`` and
reuses the exact payload-building approach shipped in
``proof_machinery_descent_geo.py`` (Wave B2): a frozen ``_Spec`` per
substage, a thin ``_ProofBase`` shim, and translation/scale-invariant
integer coordinate families whose target identity is asserted in-generator
*before* being emitted as an oracle check.

Every generator here is gated by
``scripts/certify_stage_samples.py --stage <id> --expect <Clevel> --n 25``
before being considered shipped.

Skipped by design (per Wave-B3 scope): 27.11 (spiral-similarity/homothety
as a first-class relation) and 27.12 (inversion/pole-polar) -- both need new
ops that do not exist yet.

Partial scope note: 27.9 covers Ptolemy and Stewart (both reduce to exact
polynomial identities on squared lengths -- no new op needed) but NOT
law-of-sines. Every triangle has a circumcircle, so a bare
``circle_membership`` check on three vertices is tautologically true and
would not exercise any real content; certifying a/sinA=2R needs a dedicated
rational-trig or circumradius-ratio op that does not exist yet.
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import dataclass
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry

__all__: list[str] = []


# ---------------------------------------------------------------------------
# Shared helpers (self-contained -- mirrors proof_machinery_descent_geo.py)
# ---------------------------------------------------------------------------


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _payload(data: dict[str, object]) -> str:
    raw = json.dumps(data).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _det(a: list[int], b: list[int], c: list[int]) -> int:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _det3(m: list[list[int]]) -> int:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def _det4(rows: list[list[int]]) -> int:
    total = 0
    for column in range(4):
        minor = [[rows[row][col] for col in range(4) if col != column] for row in range(1, 4)]
        sign = -1 if column % 2 else 1
        total += sign * rows[0][column] * _det3(minor)
    return total


def _concyclic(points: list[list[int]]) -> bool:
    rows = [[x * x + y * y, x, y, 1] for x, y in points]
    return _det4(rows) == 0


def _vec(p: list[int], q: list[int]) -> list[int]:
    """Direction vector from ``p`` to ``q`` (i.e. ``q - p``)."""

    return [q[0] - p[0], q[1] - p[1]]


def _dot(u: list[int], v: list[int]) -> int:
    return u[0] * v[0] + u[1] * v[1]


def _cross(u: list[int], v: list[int]) -> int:
    return u[0] * v[1] - u[1] * v[0]


def _dist2(a: list[int], b: list[int]) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _directed_angle_eq(u1: list[int], v1: list[int], u2: list[int], v2: list[int]) -> bool:
    return _cross(u1, v1) * _dot(u2, v2) == _cross(u2, v2) * _dot(u1, v1)


def _gaussian_mul(left: list[int], right: list[int]) -> list[int]:
    return [
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    ]


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    domain: Domain
    problem_types: tuple[str, ...]
    builder: Callable[["_Spec", str, random.Random], Problem]


class _ProofBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return self._spec.domain

    @property
    def problem_types(self) -> list[str]:
        return list(self._spec.problem_types)

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        # Honor an explicit ``seed=`` when the loader has not supplied ``_rng``.
        # Production passes ``_rng`` (unchanged); the ``seed=`` branch makes
        # tests/manual draws reproducible now that the decide-conversions have
        # real 50/50 branches (a constant answer used to hide the global-random
        # fallthrough). Mirrors olympiad_capstone.generate.
        rng = kwargs.get("_rng")
        if rng is None:
            seed = kwargs.get("seed")
            rng = random.Random(seed) if seed is not None else random
        selected = problem_type or rng.choice(self._spec.problem_types)
        if selected not in self._spec.problem_types:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self._spec.problem_types!r}")
        return self._spec.builder(self._spec, selected, rng)


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    spec: _Spec,
    problem_type: str,
    numeric_answer: float | None = None,
    cert_payload: str | None = None,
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
        cert_payload=cert_payload,
    )


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_ProofBase,),
        {"_spec": spec, "__module__": __name__, "__doc__": f"Generator for substage {spec.stage}."},
    )
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


def _geo_problem(
    *,
    surface: str,
    checks: list[dict[str, object]],
    answer: str,
    leaf: str,
    family: str,
    substage: str,
    strategy: str,
    goal: str,
    title_templates: tuple[str, ...],
    rng: random.Random,
    spec: _Spec,
    problem_type: str,
    eval_steps: tuple[str, ...] = (),
) -> Problem:
    data = {
        "check_id": "verified_geometry_predicates",
        "family": family,
        "substage": substage,
        "answer": answer,
        "certifies_leaf": leaf,
        "surface": surface,
        "checks": checks,
    }
    encoded = _payload(data)
    # ``eval_steps`` surface the discriminating integer/rational recompute (power
    # of a point, angular defect, tangency discriminant, cross-ratio value) ON
    # the trace so the verdict is visibly derived, not just marker-verified.
    eval_lines = tuple(_step(f"eval: {content}", "eval") for content in eval_steps)
    steps = (
        _step(f"given: {surface}", "given"),
        _step(f"goal: {goal}", "goal"),
        _step(f"recognize: strategy={strategy}", "recognize"),
        _step("claim: P0 = coords ∈ ℤ²", "claim"),
        # 2026-09-04: this line carried `verified_goal family={family}` -- the
        # generator's registry name, which for band 27 spells the VERDICT
        # (`geo_cyclic_27_6` vs `geo_not_cyclic_27_6`): the answer leak
        # CLAUDE.md records as merely relocated from `goal:` in July. The
        # oracle-naming `check:`/`verified_by:` pair is gone with it; the
        # payload oracle never read either.
        _step(f"prove_leaf: {leaf}", "prove_leaf"),
        _step(f"check: recompute {leaf}", "check"),
        *eval_lines,
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(rng, title_templates, surface=surface)
    return _problem(
        question=question, steps=steps, answer=answer, spec=spec, problem_type=problem_type,
        cert_payload=encoded,
    )


def _leaf_data(
    *, family: str, substage: str, answer: str, certifies_leaf: str, surface: str, checks: list[dict[str, object]]
) -> dict[str, object]:
    return {
        "check_id": "verified_geometry_predicates",
        "family": family,
        "substage": substage,
        "answer": answer,
        "certifies_leaf": certifies_leaf,
        "surface": surface,
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# 27.1 -- point/line/circle declaration + nondegeneracy preconditions
# ---------------------------------------------------------------------------


def _build_27_1(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.1 declaration + nondegeneracy -- C2, reuses det_zero/nonzero/positive/circle_membership.

    Declares a point A, a line through B,C (B!=C), and a circle centered O
    with radius r containing point D. Every nondegeneracy precondition is
    recomputed exactly: A is off line BC (det_zero=False), B!=C (nonzero
    squared distance), and the circle has strictly positive radius^2 with D
    genuinely on it -- all hold for ANY choice satisfying the constraints,
    varied per instance via a seeded rng.

    Answer channel = the RECOMPUTED nondegeneracy verdict (2026-07-23 diversity
    fix: was a constant-answer *certify-holds* lane collapsing the 10×-weighted
    answer token to one string). Now a DECIDE task over 3 mutually-exclusive
    classes: nondeg (all preconditions hold), or a single violated precondition
    -- A on line BC (det=0), or D off ⊙O (pow≠0). B≠C is kept invariant. The
    det_zero/circle_membership checks carry the true `expected`, the binder
    recomputes the verdict from those two bits, and corrupting either the answer
    or any check refutes (0 accept-leak). The failing discriminant is surfaced
    on-trace via eval lines.
    """

    while True:
        a = [rng.randint(-9, 9), rng.randint(-9, 9)]
        b = [rng.randint(-9, 9), rng.randint(-9, 9)]
        c = [rng.randint(-9, 9), rng.randint(-9, 9)]
        if b != c and _det(a, b, c) != 0:
            break
    ox, oy = rng.randint(-9, 9), rng.randint(-9, 9)
    o = [ox, oy]
    leg_x = rng.randint(1, 9)
    leg_y = rng.randint(1, 9)
    d = [ox + leg_x, oy + leg_y]
    radius2 = leg_x * leg_x + leg_y * leg_y

    mode = rng.choices(("nondeg", "collinear", "off_circle"), weights=(0.5, 0.25, 0.25), k=1)[0]
    if mode == "collinear":
        # Force A onto line BC: A = B + k·(C−B) for integer k ∉ {0,1} (≠B, ≠C).
        while True:
            k = rng.choice([-2, -1, 2, 3])
            a = [b[0] + k * (c[0] - b[0]), b[1] + k * (c[1] - b[1])]
            if a != b and a != c:
                break
    elif mode == "off_circle":
        while True:
            dx = rng.choice([-2, -1, 1, 2])
            dy = rng.choice([-2, -1, 1, 2])
            d = [ox + leg_x + dx, oy + leg_y + dy]
            if _dist2(o, d) != radius2:
                break

    bc2 = _dist2(b, c)
    det_abc = _det(a, b, c)
    pow_d = _dist2(o, d) - radius2
    collinear = det_abc == 0
    d_on_circle = pow_d == 0
    assert bc2 != 0
    assert radius2 > 0
    # exactly one failure mode at a time (or none)
    assert (collinear, d_on_circle) in {(False, True), (True, True), (False, False)}
    surface = f"A={a}, line(B={b},C={c}), circle O={o} r²={radius2} through D={d}"
    checks = [
        {"op": "det_zero", "a": a, "b": b, "c": c, "expected": collinear},
        {"op": "nonzero", "value": bc2},
        {"op": "positive", "value": radius2},
        {"op": "circle_membership", "center": o, "point": d, "radius2": radius2, "expected": d_on_circle},
    ]
    if collinear:
        answer = "degenerate: A∈line(BC)"
        goal = "decide nondeg(A,line(BC),⊙(O,r²)) : A collinear with B,C"
    elif not d_on_circle:
        answer = "degenerate: D∉circle(O,r²)"
        goal = "decide nondeg(A,line(BC),⊙(O,r²)) : D off ⊙O"
    else:
        answer = "nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²)"
        goal = "decide nondeg(A,line(BC),⊙(O,r²))"
    eval_steps = (
        f"det(A,B,C)={det_abc}; =0⟺A∈line(BC)",
        f"pow(D)=dist²(O,D)−r²({radius2})={pow_d}; =0⟺D∈⊙O",
    )
    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_decl",
        family="geo_declaration_27_1",
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal=goal,
        eval_steps=eval_steps,
        title_templates=(
            "Decide whether the declaration {surface} is nondegenerate.",
            "Given {surface}, evaluate every nondegeneracy precondition exactly.",
            "Recompute the point/line/circle nondegeneracy checks and decide for {surface}.",
            "Close the declaration leaf for {surface}.",
            "Declare the point, line, and circle for {surface}; is any of them degenerate?",
            "Is the declaration {surface} nondegenerate? Recompute each precondition.",
            "Check whether {surface} hits a degenerate case (collinearity, coincidence, off-circle).",
            "Discharge the nondegeneracy decision for the configuration {surface}.",
        ),
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


# ---------------------------------------------------------------------------
# 27.2 -- incidence: on_line / on_circle / between / midpoint / foot
# ---------------------------------------------------------------------------


def _build_27_2(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.2 incidence relations -- C2, reuses det_zero/circle_membership/midpoint_num/dot_zero.

    Five incidence flavors, all recomputed exactly from integer coordinates
    constructed so the relation holds by algebraic identity, never asserted
    without a witness:

    * on_line: P = A + k*(B-A) for an explicit integer k, so det_zero(A,B,P)=0.
    * on_circle: P = O + (leg_x,leg_y) with radius2 = leg_x^2+leg_y^2 exactly.
    * midpoint: A,B share parity so M is a genuine integer midpoint.
    * between: P = A + k*(u) for 0 < k < n on a segment A,A+n*u -- strict
      betweenness recomputed via dot(AP,AB) strictly between 0 and dot(AB,AB)
      (rotation-invariant, not an axis-aligned hack).
    * foot: F = A + k*(B-A) on line AB; Q = F + n*rotate90(B-A) makes QF
      exactly perpendicular to AB for ANY nonzero n (rotate90 identity).
    """

    if selected == "on_line":
        while True:
            a = [rng.randint(-9, 9), rng.randint(-9, 9)]
            b = [rng.randint(-9, 9), rng.randint(-9, 9)]
            if a != b:
                break
        k = rng.choice([v for v in range(-3, 4) if v not in (0, 1)])
        d = _vec(a, b)
        p = [a[0] + k * d[0], a[1] + k * d[1]]
        assert _det(a, b, p) == 0
        surface = f"A={a}, B={b}, P={p}"
        checks = [
            {"op": "det_zero", "a": a, "b": b, "c": p, "expected": True},
            {"op": "nonzero", "value": d[0] * d[0] + d[1] * d[1]},
        ]
        answer = "on_line(P,A,B)"
        goal = "decide the incidence relation of the marked point: on_line/on_circle/midpoint/between/foot"
        family = "geo_incidence_on_line_27_2"
    elif selected == "on_circle":
        ox, oy = rng.randint(-9, 9), rng.randint(-9, 9)
        o = [ox, oy]
        leg_x = rng.randint(1, 9)
        leg_y = rng.randint(1, 9)
        p = [ox + leg_x, oy + leg_y]
        radius2 = leg_x * leg_x + leg_y * leg_y
        assert _dist2(o, p) == radius2
        surface = f"O={o}, r²={radius2}, P={p}"
        checks = [
            {"op": "circle_membership", "center": o, "point": p, "radius2": radius2, "expected": True},
            {"op": "positive", "value": radius2},
        ]
        answer = "on_circle(P,O)"
        goal = "decide the incidence relation of the marked point: on_line/on_circle/midpoint/between/foot"
        family = "geo_incidence_on_circle_27_2"
    elif selected == "midpoint":
        parity = rng.choice((0, 1))
        a = [rng.randint(-9, 9) * 2 + parity, rng.randint(-9, 9) * 2 + parity]
        b = [rng.randint(-9, 9) * 2 + parity, rng.randint(-9, 9) * 2 + parity]
        while b == a:
            b = [rng.randint(-9, 9) * 2 + parity, rng.randint(-9, 9) * 2 + parity]
        m = [(a[0] + b[0]) // 2, (a[1] + b[1]) // 2]
        assert 2 * m[0] == a[0] + b[0] and 2 * m[1] == a[1] + b[1]
        surface = f"A={a}, B={b}, M={m}"
        checks = [
            {"op": "midpoint_num", "a": a, "b": b, "midpoint_num": [a[0] + b[0], a[1] + b[1]], "expected": True},
        ]
        answer = "midpoint(M,A,B)"
        goal = "decide the incidence relation of the marked point: on_line/on_circle/midpoint/between/foot"
        family = "geo_incidence_midpoint_27_2"
    elif selected == "between":
        n = rng.randint(2, 6)
        ux = rng.choice([v for v in range(-4, 5) if v != 0])
        uy = rng.choice([v for v in range(-4, 5) if v != 0])
        a = [rng.randint(-6, 6), rng.randint(-6, 6)]
        b = [a[0] + n * ux, a[1] + n * uy]
        k = rng.randint(1, n - 1)
        p = [a[0] + k * ux, a[1] + k * uy]
        ap = _vec(a, p)
        ab = _vec(a, b)
        dot_ap_ab = _dot(ap, ab)
        dot_ab_ab = _dot(ab, ab)
        assert _det(a, b, p) == 0
        assert 0 < dot_ap_ab < dot_ab_ab
        surface = f"A={a}, B={b}, P={p}"
        checks = [
            {"op": "det_zero", "a": a, "b": b, "c": p, "expected": True},
            {"op": "positive", "value": dot_ap_ab},
            {"op": "compare_ge", "left": dot_ab_ab - 1, "right": dot_ap_ab},
        ]
        answer = "between(P,A,B)"
        goal = "decide the incidence relation of the marked point: on_line/on_circle/midpoint/between/foot"
        family = "geo_incidence_between_27_2"
    elif selected == "foot":
        a = [rng.randint(-8, 8), rng.randint(-8, 8)]
        d = [rng.choice([v for v in range(-4, 5) if v != 0]), rng.choice([v for v in range(-4, 5) if v != 0])]
        b = [a[0] + d[0], a[1] + d[1]]
        k = rng.randint(-3, 3)
        f = [a[0] + k * d[0], a[1] + k * d[1]]
        perp = [-d[1], d[0]]
        n = rng.choice([v for v in range(-3, 4) if v != 0])
        q = [f[0] + n * perp[0], f[1] + n * perp[1]]
        qf = _vec(f, q)
        ab = _vec(a, b)
        assert _det(a, b, f) == 0
        assert _dot(qf, ab) == 0
        surface = f"A={a}, B={b}, Q={q}, F={f}"
        checks = [
            {"op": "det_zero", "a": a, "b": b, "c": f, "expected": True},
            {"op": "dot_zero", "u": qf, "v": ab, "expected": True},
        ]
        answer = "foot(F,Q,AB)"
        goal = "decide the incidence relation of the marked point: on_line/on_circle/midpoint/between/foot"
        family = "geo_incidence_foot_27_2"
    else:
        raise ValueError(f"unsupported problem_type {selected!r}")

    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_inc",
        family=family,
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal=goal,
        title_templates=_TITLES_27_2_COLLINEAR if selected in ("on_line", "between") else _TITLES_27_2,
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


_TITLES_27_2 = (
    "Certify the incidence relation for {surface}.",
    "Given {surface}, verify the declared incidence exactly.",
    "Recompute the incidence identity for {surface}.",
    "Close the incidence leaf for {surface}.",
    "Confirm the stated incidence relation holds exactly for {surface}.",
    "Does the incidence claim hold for {surface}? Recompute it exactly.",
    "Discharge the incidence check for {surface}.",
    "Verify, from integer coordinates, the incidence relation in {surface}.",
)
# on_line and between draw the same surface (A, B, P on one line), so the
# question names both relations it decides between (repair queue D-72: the
# old titles left the candidate relations unsaid, a hidden choice). The
# coordinates decide which one holds; neither label string is printed.
_TITLES_27_2_COLLINEAR = (
    "Decide whether P lies strictly between A and B or on line AB outside the segment, for {surface}.",
    "Given {surface}, is P strictly between A and B, or on line AB outside segment AB? Recompute it exactly.",
    "Recompute the incidence of P for {surface}: strictly between A and B, or on line AB outside the segment?",
    "Close the incidence leaf for {surface}: P strictly between A and B, or P on line AB outside segment AB.",
    "For {surface}, confirm whether P is strictly between A and B or on line AB beyond the segment.",
    "Does P lie strictly between A and B, or on line AB outside the segment, for {surface}? Recompute it exactly.",
    "Discharge the incidence check for {surface}: strictly between A and B, or on line AB outside segment AB?",
    "Verify from integer coordinates whether P is strictly between A and B or on line AB outside the segment, for {surface}.",
)


# ---------------------------------------------------------------------------
# 27.3 -- parallel / perpendicular + directed-angle line-invariance
# ---------------------------------------------------------------------------


def _build_27_3(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.3 parallel/perpendicular + angle rule -- C2, reuses dot_zero/det_zero/directed_angle_eq.

    * perpendicular: v=rotate90(u)*scale is exactly perpendicular to u for
      ANY u,scale (dot_zero), and not parallel to it (det_zero on the two
      vectors treated as points from the origin, expected False).
    * parallel: v=m*u for integer m!=1 is exactly parallel to u for ANY
      u,m (det_zero on the origin/u/v triple, expected True) and not
      perpendicular (dot_zero expected False, since dot=m*|u|^2 with m!=0).
    * angle_invariance: the directed angle between two lines does not depend
      on which nonzero-scaled/oriented direction vector represents each line
      -- dang(k*u,m*v)=dang(u,v) mod pi is an exact algebraic identity for
      ANY nonzero k,m,u,v (this is precisely why directed-angle notation is
      well-defined on lines, not just rays -- the foundational angle rule
      that makes directed-angle chasing legal).
    """

    if selected == "perpendicular":
        p = rng.randint(1, 9)
        q = rng.randint(1, 9)
        u = [p, q]
        scale = rng.randint(1, 4)
        v = [-q * scale, p * scale]
        assert _dot(u, v) == 0
        origin = [0, 0]
        assert _det(origin, u, v) != 0
        surface = f"u={u}, v={v}"
        checks = [
            {"op": "dot_zero", "u": u, "v": v, "expected": True},
            {"op": "det_zero", "a": origin, "b": u, "c": v, "expected": False},
        ]
        answer = "u⟂v"
        goal = "decide the directed-angle relation on (u,v): u⟂v / u∥v / dang(ku,mv)=dang(u,v)"
        family = "geo_perpendicular_27_3"
    elif selected == "parallel":
        p = rng.randint(1, 9)
        q = rng.randint(1, 9)
        u = [p, q]
        m = rng.choice((-3, -2, 2, 3))
        v = [m * p, m * q]
        origin = [0, 0]
        assert _det(origin, u, v) == 0
        assert _dot(u, v) != 0
        surface = f"u={u}, v={v}"
        checks = [
            {"op": "det_zero", "a": origin, "b": u, "c": v, "expected": True},
            {"op": "dot_zero", "u": u, "v": v, "expected": False},
        ]
        answer = "u∥v"
        goal = "decide the directed-angle relation on (u,v): u⟂v / u∥v / dang(ku,mv)=dang(u,v)"
        family = "geo_parallel_27_3"
    elif selected == "angle_invariance":
        u = [rng.randint(1, 9), rng.randint(1, 9)]
        v = [rng.randint(1, 9), rng.randint(-9, -1)]
        k = rng.choice((-3, -2, 2, 3))
        m = rng.choice((-3, -2, 2, 3))
        u2 = [k * u[0], k * u[1]]
        v2 = [m * v[0], m * v[1]]
        for vector in (u, v, u2, v2):
            assert vector != [0, 0]
        assert _directed_angle_eq(u, v, u2, v2)
        surface = f"u={u}, v={v}, u2={u2}, v2={v2}"
        checks = [
            {"op": "directed_angle_eq", "u1": u, "v1": v, "u2": u2, "v2": v2, "expected": True},
        ]
        answer = "dang(ku,mv)=dang(u,v)"
        goal = "decide the directed-angle relation on (u,v): u⟂v / u∥v / dang(ku,mv)=dang(u,v)"
        family = "geo_angle_invariance_27_3"
    else:
        raise ValueError(f"unsupported problem_type {selected!r}")

    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_par",
        family=family,
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal=goal,
        title_templates=_TITLES_27_3_ANGLE if selected == "angle_invariance" else _TITLES_27_3_PERP_PAR,
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


_TITLES_27_3_ANGLE = (
    "Certify the direction-vector relation for {surface}.",
    "Given {surface}, verify the angle, parallel, or perpendicular rule exactly.",
    "Recompute the direction-vector identity for {surface}.",
    "Close the parallel, perpendicular, or angle leaf for {surface}.",
    "Confirm the parallel, perpendicular, or angle relation declared in {surface}.",
    "Does {surface} satisfy the stated direction-vector rule? Recompute it.",
    "Discharge the angle-rule leaf for {surface}.",
    "Verify the exact direction-vector identity underlying {surface}.",
)
# perpendicular and parallel draw the same surface (u, v), so every question
# names the two relations it decides between (repair queue D-72: five of the
# eight old titles named no relation, a hidden choice). The vectors decide
# which one holds; the labels u⟂v / u∥v are not printed.
_TITLES_27_3_PERP_PAR = (
    "Decide whether u and v are perpendicular or parallel for {surface}.",
    "Given {surface}, are u and v perpendicular or parallel? Verify it exactly.",
    "Recompute the direction-vector relation for {surface}: perpendicular or parallel?",
    "Close the perpendicular-or-parallel leaf for {surface}.",
    "Confirm whether the vectors {surface} are perpendicular or parallel.",
    "Are the direction vectors {surface} perpendicular or parallel? Recompute it.",
    "Discharge the perpendicular-or-parallel leaf for {surface}.",
    "Verify the exact direction-vector identity for {surface}: is u perpendicular or parallel to v?",
)


# ---------------------------------------------------------------------------
# 27.6 -- cyclic-quadrilateral characterization
# ---------------------------------------------------------------------------


def _no_collinear_triple(four: list[list[int]]) -> bool:
    return all(
        _det(four[i], four[j], four[k]) != 0
        for i in range(4)
        for j in range(i + 1, 4)
        for k in range(j + 1, 4)
    )


def _build_27_6(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.6 cyclic-quadrilateral characterization -- C2, DECIDE task (yes/no).

    Four points relative to a declared circle O,r². With probability ½ the
    quadrilateral is genuinely cyclic (all four on ⊙O, from the Pythagorean
    identity s²+t²=r²); otherwise ONE vertex is nudged off ⊙O so the four are
    genuinely non-concyclic (det4≠0) while staying in general position (no
    collinear triple, all distinct). The task exercises the *characterization*
    of cyclic quadrilaterals -- existence of a common circumcircle -- as a
    complement to 27.5's determinant/directed-angle criterion.

    Answer channel = the RECOMPUTED cyclic verdict `cyclic(ABCD)` /
    `not_cyclic(ABCD)` (2026-07-23 diversity fix: was a constant-answer
    *certify-holds* lane, collapsing the 10×-weighted answer token to a single
    string). Now a real bit: the per-vertex circle_membership + concyclic_det
    checks carry the true `expected`, the binder recomputes the verdict from
    them, and corrupting either the answer or any check refutes (0 accept-leak).
    Signal lives in both the trace AND the balanced verdict; the surface still
    varies 200/200.
    """

    ox, oy = rng.randint(-9, 9), rng.randint(-9, 9)
    s = rng.randint(1, 8)
    t = rng.randint(1, 8)
    while s == t:
        t = rng.randint(1, 8)
    radius2 = s * s + t * t
    candidates = [
        [ox + s, oy + t],
        [ox - s, oy + t],
        [ox + s, oy - t],
        [ox - s, oy - t],
        [ox + t, oy + s],
        [ox - t, oy + s],
        [ox + t, oy - s],
        [ox - t, oy - s],
    ]
    while True:
        four = rng.sample(candidates, 4)
        if len({tuple(p) for p in four}) != 4:
            continue
        if _no_collinear_triple(four):
            break

    is_cyclic = rng.random() < 0.5
    if not is_cyclic:
        # Nudge exactly one vertex off ⊙O; keep general position + distinctness.
        idx = rng.randrange(4)
        base = four[idx]
        while True:
            dx = rng.choice([-3, -2, -1, 1, 2, 3])
            dy = rng.choice([-3, -2, -1, 1, 2, 3])
            moved = [base[0] + dx, base[1] + dy]
            trial = [p[:] for p in four]
            trial[idx] = moved
            if len({tuple(p) for p in trial}) != 4:
                continue
            if not _no_collinear_triple(trial):
                continue
            if _concyclic(trial):  # landed back on some common circle -- reject
                continue
            four = trial
            break

    a, b, c, d = four
    o = [ox, oy]
    dists = [_dist2(o, p) for p in four]
    powers = [dd - radius2 for dd in dists]  # power of each vertex wrt ⊙O; 0 ⟺ on ⊙O
    memberships = [pw == 0 for pw in powers]
    cyclic = _concyclic(four)
    assert cyclic is is_cyclic
    surface = f"O={o}, r²={radius2}, A={a}, B={b}, C={c}, D={d}"
    checks = [
        {"op": "circle_membership", "center": o, "point": a, "radius2": radius2, "expected": memberships[0]},
        {"op": "circle_membership", "center": o, "point": b, "radius2": radius2, "expected": memberships[1]},
        {"op": "circle_membership", "center": o, "point": c, "radius2": radius2, "expected": memberships[2]},
        {"op": "circle_membership", "center": o, "point": d, "radius2": radius2, "expected": memberships[3]},
        {"op": "concyclic_det", "a": a, "b": b, "c": c, "d": d, "expected": cyclic},
    ]
    answer = "cyclic(ABCD)" if cyclic else "not_cyclic(ABCD)"
    goal = "decide cyclic(ABCD) via circumcircle membership: cyclic(ABCD) / not_cyclic(ABCD)"
    eval_steps = (
        f"dist²(O,·): A={dists[0]}, B={dists[1]}, C={dists[2]}, D={dists[3]}",
        f"pow=dist²−r²({radius2})=({powers[0]},{powers[1]},{powers[2]},{powers[3]}); =0⟺∈⊙O",
    )
    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_cyc",
        family="geo_cyclic_char_27_6",
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal=goal,
        eval_steps=eval_steps,
        title_templates=(
            "Decide whether ABCD is cyclic via a common circumcircle for {surface}.",
            "Given {surface}, evaluate the cyclic-quadrilateral characterization.",
            "Recompute the common-circle membership for all four vertices and decide concyclicity: {surface}.",
            "Close the cyclic-characterization leaf for {surface}.",
            "Do all four vertices of {surface} share one circumcircle? Decide.",
            "Do A, B, C, D in {surface} lie on a common circle? Evaluate the characterization.",
            "Discharge the concyclicity leaf (cyclic or not) for {surface}.",
            "Recompute, from coordinates, whether {surface} is a cyclic quadrilateral.",
        ),
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


# ---------------------------------------------------------------------------
# 27.7 -- congruence / similarity (orientation-tagged)
# ---------------------------------------------------------------------------

_UNIT_GAUSSIANS: tuple[tuple[int, int], ...] = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _build_27_7(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.7 congruence/similarity (orientation-tagged) -- C2, first use of similar_orientation.

    Spiral-similarity construction over the Gaussian integers: for a
    nondegenerate triangle A,B,C with u=B-A, v=C-A, and ANY nonzero
    z=(p,q), the direct image u2=u*z, v2=v*z satisfies the oracle's
    orientation identity u*v2==v*u2 by associativity/commutativity of
    complex multiplication -- (u*v)*z==(v*u)*z. The reflect image
    u2=conj(u)*z, v2=conj(v)*z satisfies the reflected identity
    u*conj(v2)==v*conj(u2), i.e. (u*v)*conj(z)==(v*u)*conj(z), again exact
    for ANY z. z is restricted to the four unit Gaussian integers (|z|^2=1,
    ratio 1) for the congruent_* flavors -- genuine congruence, not just
    similarity.
    """

    while True:
        a = [rng.randint(-8, 8), rng.randint(-8, 8)]
        b = [rng.randint(-8, 8), rng.randint(-8, 8)]
        c = [rng.randint(-8, 8), rng.randint(-8, 8)]
        if _det(a, b, c) != 0:
            break
    u = _vec(a, b)
    v = _vec(a, c)
    is_congruent = selected.startswith("congruent")
    is_reflect = selected.endswith("reflect")
    if is_congruent:
        p, q = rng.choice(_UNIT_GAUSSIANS)
    else:
        p = rng.choice([x for x in range(-4, 5) if x != 0])
        q = rng.choice([x for x in range(-4, 5) if x != 0])
    z = [p, q]
    a2 = [rng.randint(-8, 8), rng.randint(-8, 8)]
    if is_reflect:
        u2 = _gaussian_mul([u[0], -u[1]], z)
        v2 = _gaussian_mul([v[0], -v[1]], z)
    else:
        u2 = _gaussian_mul(u, z)
        v2 = _gaussian_mul(v, z)
    b2 = [a2[0] + u2[0], a2[1] + u2[1]]
    c2 = [a2[0] + v2[0], a2[1] + v2[1]]

    check_u2 = _vec(a2, b2)
    check_v2 = _vec(a2, c2)
    if is_reflect:
        check_u2 = [check_u2[0], -check_u2[1]]
        check_v2 = [check_v2[0], -check_v2[1]]
    assert _gaussian_mul(u, check_v2) == _gaussian_mul(v, check_u2)

    kind = "congruent" if is_congruent else "similar"
    orientation = "orientation-reversing" if is_reflect else "direct"
    kind_sym = "cong" if is_congruent else "sim"
    orient_sym = "refl" if is_reflect else "dir"
    surface = f"A={a}, B={b}, C={c}, A2={a2}, B2={b2}, C2={c2}"
    checks = [
        {
            "op": "similar_orientation",
            "a": a,
            "b": b,
            "c": c,
            "a2": a2,
            "b2": b2,
            "c2": c2,
            "reflect": is_reflect,
            "expected": True,
        },
    ]
    answer = f"{kind_sym}(ABC,A2B2C2,{orient_sym})"
    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_sim",
        family=f"geo_{kind}_{'reflect' if is_reflect else 'direct'}_27_7",
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal="classify ABC↦A2B2C2: {sim,cong}×{dir,refl}",
        title_templates=(
            f"Certify ABC is {kind} to A2B2C2 ({orientation}): " + "{surface}.",
            "Given {surface}, verify the " + f"{orientation} {kind}" + " relation.",
            f"Close the orientation-tagged {kind} leaf for " + "{surface}.",
            f"Recompute the spiral-similarity identity ({orientation}) for " + "{surface}.",
            f"Confirm ABC and A2B2C2 are {kind} under a {orientation} map: " + "{surface}.",
            "Why does the " + f"{orientation} {kind}" + " relation hold for " + "{surface}?",
            f"Discharge the {kind} ({orientation}) check for " + "{surface}.",
            "Verify the spiral-similarity construction tags ABC/A2B2C2 as " + f"{kind} ({orientation})" + " for " + "{surface}.",
        ),
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


# ---------------------------------------------------------------------------
# 27.9 -- Ptolemy / Stewart length relations
# ---------------------------------------------------------------------------

_PYTHAGOREAN_TRIPLES: tuple[tuple[int, int, int], ...] = (
    (3, 4, 5),
    (5, 12, 13),
    (8, 15, 17),
    (7, 24, 25),
    (20, 21, 29),
    (9, 40, 41),
)


def _build_27_9(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.9 Ptolemy/Stewart length relations -- C2, reuses distance2/det_zero/eq (no new op).

    Ptolemy: a Pythagorean-triple-sided rectangle has AC=BD=hyp, so
    Ptolemy's relation AC*BD=AB*CD+BC*DA reduces to the exact integer
    identity hyp^2=leg1^2+leg2^2 -- no square roots needed, and true for
    ANY Pythagorean triple.

    Stewart: cevian AD to BC=[0,0]-[a,0] with D=[m,0] (m+n=a) and apex
    A=(px,py) satisfies AC^2*m+AB^2*n=BC*(AD^2+m*n) exactly for ANY
    integer px,py,m,n -- verified algebraically (expand both sides in px)
    and reconfirmed in-generator per instance.
    """

    if selected == "ptolemy":
        leg1, leg2, hyp = rng.choice(_PYTHAGOREAN_TRIPLES)
        if rng.random() < 0.5:
            leg1, leg2 = leg2, leg1
        ox, oy = rng.randint(-6, 6), rng.randint(-6, 6)
        a = [ox, oy]
        b = [ox + leg1, oy]
        c = [ox + leg1, oy + leg2]
        d = [ox, oy + leg2]
        ac2 = _dist2(a, c)
        bd2 = _dist2(b, d)
        ab2 = _dist2(a, b)
        cd2 = _dist2(c, d)
        bc2 = _dist2(b, c)
        da2 = _dist2(d, a)
        assert ac2 == hyp * hyp
        assert bd2 == hyp * hyp
        assert ab2 == leg1 * leg1 and cd2 == leg1 * leg1
        assert bc2 == leg2 * leg2 and da2 == leg2 * leg2
        assert ac2 == ab2 + bc2
        surface = f"A={a}, B={b}, C={c}, D={d}"
        checks = [
            {"op": "distance2", "a": a, "b": c, "equals": ac2},
            {"op": "distance2", "a": b, "b": d, "equals": bd2},
            {"op": "distance2", "a": a, "b": b, "equals": ab2},
            {"op": "distance2", "a": c, "b": d, "equals": cd2},
            {"op": "distance2", "a": b, "b": c, "equals": bc2},
            {"op": "distance2", "a": d, "b": a, "equals": da2},
            {"op": "eq", "left": ac2, "right": ab2 + bc2},
        ]
        answer = "AC·BD=AB·CD+BC·DA"
        family = "geo_ptolemy_27_9"
        goal = "select the applicable length relation: ptolemy(AC·BD=AB·CD+BC·DA) / stewart(AC²·m+AB²·n=BC·(AD²+mn))"
    elif selected == "stewart":
        m = rng.randint(1, 9)
        n = rng.randint(1, 9)
        a_bc = m + n
        px = rng.randint(0, a_bc)
        py = rng.randint(1, 8)
        b = [0, 0]
        c = [a_bc, 0]
        d = [m, 0]
        apex = [px, py]
        c_side2 = _dist2(apex, b)
        b_side2 = _dist2(apex, c)
        d_side2 = _dist2(apex, d)
        lhs = b_side2 * m + c_side2 * n
        rhs = a_bc * (d_side2 + m * n)
        assert lhs == rhs
        assert _det(b, c, d) == 0
        surface = f"A={apex}, B={b}, C={c}, D={d}"
        checks = [
            {"op": "distance2", "a": apex, "b": b, "equals": c_side2},
            {"op": "distance2", "a": apex, "b": c, "equals": b_side2},
            {"op": "distance2", "a": apex, "b": d, "equals": d_side2},
            {"op": "det_zero", "a": b, "b": c, "c": d, "expected": True},
            {"op": "eq", "left": lhs, "right": rhs},
        ]
        answer = "AC²·m+AB²·n=BC·(AD²+mn)"
        family = "geo_stewart_27_9"
        goal = "select the applicable length relation: ptolemy(AC·BD=AB·CD+BC·DA) / stewart(AC²·m+AB²·n=BC·(AD²+mn))"
    else:
        raise ValueError(f"unsupported problem_type {selected!r}")

    return _geo_problem(
        surface=surface,
        checks=checks,
        answer=answer,
        leaf="L_len",
        family=family,
        substage=spec.stage,
        strategy="geometry_leaf_verification",
        goal=goal,
        title_templates=(
            "Certify the length relation for {surface}.",
            "Given {surface}, verify the classical length identity exactly.",
            "Recompute the squared-length relation for {surface}.",
            "Close the length-relation leaf for {surface}.",
            "Confirm the classical length identity declared in {surface}.",
            "Does the stated length relation hold exactly for {surface}? Recompute it.",
            "Discharge the length-relation leaf for {surface}.",
            "Verify, from exact squared-length arithmetic, the identity in {surface}.",
        ),
        rng=rng,
        spec=spec,
        problem_type=selected,
    )


# ---------------------------------------------------------------------------
# 27.15 -- full mixed configuration proof (C3 assembly)
# ---------------------------------------------------------------------------


def _build_27_15(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """27.15 full mixed configuration proof -- C3, two verified_goal leaves assembled.

    Two independently checkable geometry leaves over the SAME rectangle
    configuration are assembled into one target, mirroring the descent
    capstone pattern (26.14 / the shared branch-leaf C3 tests):
    (1) ABCD is cyclic (concyclic_det + the nondegeneracy determinant), and
    (2) the line through A in direction rotate90(O-A) is exactly tangent to
    the circumcircle at A (tangent_line_circle) -- both exact-integer
    identities recomputed for ANY positive r,h, then bound with
    lemma/depends_on/verified_by/assemble into a C3_PROOF_ASSEMBLY.

    HONEST C3: two GENUINELY independent load-bearing leaves (L_geo1 concyclic
    via concyclic_det, L_geo2 tangent via tangent_line_circle), each an
    external verified_geometry_predicates recompute -- corrupting EITHER leaf
    payload independently drops below C3 (0 still-C3/80 per leaf, 2026-07-20).
    Answer channel = the mixed-configuration verdict (IRREDUCIBLE oracle-pinned,
    true-by-construction); signal lives in the two varying leaf surfaces.
    """

    r = rng.randint(1, 9)
    h = rng.randint(1, 9)
    a = [0, 0]
    b = [2 * r, 0]
    c = [2 * r, 2 * h]
    d = [0, 2 * h]
    o = [r, h]
    radius2 = r * r + h * h
    assert _det(a, b, c) != 0
    assert _dist2(a, o) == radius2

    # Two INDEPENDENT bits. Concyclicity: perturb D off the circumcircle half the
    # time (A,B,C untouched, so det(A,B,C)≠0 and the tangent-at-A leaf stay
    # invariant). Tangency: use dir ⟂ OA (tangent) or a non-⟂ dir (not tangent).
    cyc_bit = rng.random() < 0.5
    if not cyc_bit:
        while True:
            dx = rng.choice([-3, -2, -1, 1, 2, 3])
            dy = rng.choice([-3, -2, -1, 1, 2, 3])
            d = [dx, 2 * h + dy]
            if d in (a, b, c):
                continue
            if not _concyclic([a, b, c, d]):
                break
    cyclic = _concyclic([a, b, c, d])
    assert cyclic is cyc_bit

    w = _vec(a, o)  # O - A (the radius at A)
    tan_bit = rng.random() < 0.5
    if tan_bit:
        tangent_dir = [-w[1], w[0]]  # ⟂ radius OA -> tangent at A
    else:
        while True:
            tangent_dir = [-w[1] + rng.choice([-2, -1, 1, 2]), w[0] + rng.choice([-1, 0, 1])]
            if tangent_dir == [0, 0]:
                continue
            if _cross(tangent_dir, w) ** 2 != radius2 * _dot(tangent_dir, tangent_dir):
                break
    tq = [a[0] + tangent_dir[0], a[1] + tangent_dir[1]]
    tan_lhs = _cross(tangent_dir, w) ** 2
    tan_rhs = radius2 * _dot(tangent_dir, tangent_dir)
    tangent_ok = tan_lhs == tan_rhs
    assert tangent_ok is tan_bit
    assert tq != a

    cyc_txt = "cyclic(ABCD)" if cyclic else "¬cyclic(ABCD)"
    tan_txt = "tangent(A,⊙O)" if tangent_ok else "¬tangent(A,⊙O)"
    answer = f"{cyc_txt} ∧ {tan_txt}"
    concyclic_detv = _det4([[x * x + y * y, x, y, 1] for x, y in (a, b, c, d)])

    surface = f"A={a}, B={b}, C={c}, D={d}, O={o}, r²={radius2}, T={tq}"

    checks1 = [
        {"op": "concyclic_det", "a": a, "b": b, "c": c, "d": d, "expected": cyclic},
        {"op": "det_zero", "a": a, "b": b, "c": c, "expected": False},
    ]
    data1 = _leaf_data(
        family="geo_mixed_concyclic_27_15",
        substage=spec.stage,
        answer=answer,
        certifies_leaf="L_geo1",
        surface=surface,
        checks=checks1,
    )
    checks2 = [
        {"op": "tangent_line_circle", "p": a, "q": tq, "center": o, "radius2": radius2, "expected": tangent_ok},
    ]
    data2 = _leaf_data(
        family="geo_mixed_tangent_27_15",
        substage=spec.stage,
        answer=answer,
        certifies_leaf="L_geo2",
        surface=surface,
        checks=checks2,
    )
    # Both independent leaf payloads travel OFF-trace as a JSON list on
    # ``Problem.cert_payload``; the trace keeps only symbolic recompute markers.
    cert_payload = _payload([data1, data2])

    cyc_exists = "∃" if cyclic else "∄"
    tan_perp = "⟂" if tangent_ok else "⟂̸"
    # Compact C3 assembly. The verbose per-leaf ceremony (claim/prove_leaf/
    # depends_on/recompute-marker check) was pure narration the C3 certifier does
    # not require -- for external-check leaves the graph needs only the two
    # ``lemma:`` declarations, the ``assemble:``/``check: deps=`` closure, and the
    # two ``verified_by:`` certificates; the discriminant ``eval:`` value carries
    # the answer-side signal. Trimming it drops the full trace from ~630 to ~470
    # tokens so the 10x-weighted answer region lands inside the 512-token
    # train/eval window (was truncated -> 0 answerable, maintainer 2026-07-23). Δ_tan
    # is abbreviated to the value: the line-circle discriminant recipe is already
    # taught in-band at 27.14, so the capstone may abbreviate it.
    steps = (
        _step(f"given: preconditions={{P0}}; {surface}", "given"),
        _step("goal: decide cyclicity ∧ tangency-at-A: {cyclic,¬cyclic}∧{tangent,¬tangent}", "goal"),
        _step("recognize: strategy=proof_assembly, cue=verified_leaves", "recognize"),
        _step(f"lemma: L_geo1 = {cyc_txt} : {cyc_exists}⊙(O,r²)", "lemma"),
        _step(f"eval: concyclic_det(ABCD)={concyclic_detv}; =0⟺cyclic", "eval"),
        _step("verified_by: L_geo1 <- verified_geometry_predicates", "verified_by"),
        _step(f"lemma: L_geo2 = {tan_txt} : {tan_perp}(OA,dir)", "lemma"),
        _step(f"eval: Δ_tan={tan_lhs - tan_rhs}; =0⟺tangent", "eval"),
        _step("verified_by: L_geo2 <- verified_geometry_predicates", "verified_by"),
        _step("assemble: target <- {L_geo1,L_geo2}", "assemble"),
        _step("check: deps={L_geo1,L_geo2}", "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "Decide concyclicity and tangency-at-A, then assemble the two leaves: {surface}.",
            "Evaluate both the cyclic-quadrilateral and tangency leaves and assemble for {surface}.",
            "Close the full mixed geometry configuration (decide each leaf) for {surface}.",
            "Build the two-leaf proof assembly (cyclic? + tangent?) for {surface}.",
            "Decide the cyclic and tangent-at-A leaves and combine them for {surface}.",
            "Does {surface} satisfy concyclicity and the tangent line at A? Assemble the two leaves.",
            "Discharge the full two-leaf configuration decision (concyclic + tangent) for {surface}.",
            "Evaluate concyclicity and tangency together as one assembled proof for {surface}.",
        ),
        surface=surface,
    )
    return _problem(
        question=question, steps=steps, answer=answer, spec=spec, problem_type=selected,
        cert_payload=cert_payload,
    )


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_SPECS: tuple[_Spec, ...] = (
    _Spec("27.1", "geo_declaration_27_1", "GeoDeclarationGenerator", "Declaration & Nondegeneracy", Domain.GEOMETRY, ("core",), _build_27_1),
    _Spec(
        "27.2",
        "geo_incidence_27_2",
        "GeoIncidenceGenerator",
        "Incidence (on_line/on_circle/between/midpoint/foot)",
        Domain.GEOMETRY,
        ("on_line", "on_circle", "midpoint", "between", "foot"),
        _build_27_2,
    ),
    _Spec(
        "27.3",
        "geo_parallel_perp_27_3",
        "GeoParallelPerpGenerator",
        "Parallel/Perpendicular + Angle Rule",
        Domain.GEOMETRY,
        ("perpendicular", "parallel", "angle_invariance"),
        _build_27_3,
    ),
    _Spec("27.6", "geo_cyclic_char_27_6", "GeoCyclicCharGenerator", "Cyclic-Quadrilateral Characterization", Domain.GEOMETRY, ("core",), _build_27_6),
    _Spec(
        "27.7",
        "geo_congruence_similarity_27_7",
        "GeoCongruenceSimilarityGenerator",
        "Congruence/Similarity (Orientation-Tagged)",
        Domain.GEOMETRY,
        ("similar_direct", "similar_reflect", "congruent_direct", "congruent_reflect"),
        _build_27_7,
    ),
    _Spec(
        "27.9",
        "geo_length_relations_27_9",
        "GeoLengthRelationsGenerator",
        "Ptolemy/Stewart Length Relations",
        Domain.GEOMETRY,
        ("ptolemy", "stewart"),
        _build_27_9,
    ),
    _Spec("27.15", "geo_full_configuration_27_15", "GeoFullConfigurationGenerator", "Full Mixed Configuration Proof", Domain.GEOMETRY, ("core",), _build_27_15),
)

for _spec in _SPECS:
    _register(_spec)
