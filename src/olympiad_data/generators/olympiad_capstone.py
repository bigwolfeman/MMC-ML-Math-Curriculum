"""Stages 17-19 and 28 olympiad capstone expansion generators."""

from __future__ import annotations

import math
import random
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.cert_payload import encode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.strategy_routes import LANE_ROUTES, recompute
from olympiad_data.generators.trace_dsl import Trace

__all__: list[str] = []


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _fmt(value: int) -> str:
    return f"{value:,}"


_COORD_STD = ((3, 4), (5, 12), (6, 8), (8, 15), (7, 24), (9, 12), (2, 3), (5, 6), (4, 7), (10, 10))


def _coord_case(edge: bool, rng: random.Random) -> tuple[int, int, int]:
    """Sample B=(dx,dy) (A anchored at origin) so AB^2 varies per seed.

    Frozen coordinates (the old constant B=(3,4) -> AB^2=25) collapsed the
    answer channel. Edge lanes reach zero/large-magnitude borders.
    """
    if edge:
        dx = rng.choice((0, 1, 99, 100, 999, 1_000))
        dy = rng.choice((100, 999, 1_000, 100_000))
    else:
        dx, dy = rng.choice(_COORD_STD)
    return dx, dy, dx * dx + dy * dy


_CRT_PAIRS = ((6, 9), (4, 6), (6, 8), (9, 12), (8, 12), (10, 15), (6, 10), (4, 10), (9, 15), (8, 10))


def draw_compatible_crt_pair(rng: random.Random) -> tuple[int, int, int, int, int, int]:
    """Sample a compatible non-coprime congruence pair so the merged residue
    varies per seed (was the frozen 'x==2 mod 6, x==8 mod 9' -> 8 mod 18).

    Returns (a, m1, b, m2, merged, lcm) with a=merged%m1, b=merged%m2, so the
    pair is compatible by construction and merges to `merged mod lcm`.
    """
    m1, m2 = rng.choice(_CRT_PAIRS)
    g = math.gcd(m1, m2)
    lcm = m1 * m2 // g
    merged = rng.randrange(lcm)
    return merged % m1, m1, merged % m2, m2, merged, lcm


def crt_merge_lines(a: int, m1: int, b: int, m2: int) -> tuple[tuple[ReasoningStep, ...], int, int]:
    """The CRT merge of x==a mod m1, x==b mod m2 (compatible), computed line by line.

    x=a+m1*t turns the second congruence into m1*t == b-a mod m2; the gcd gate divides
    through by g=gcd(m1,m2); the inverse of m1/g mod m2/g gives t; x=a+m1*t is the
    merged residue mod lcm. Ends in ``construct: x==r mod L``, the line nt_crt_pair
    recomputes. Returns (lines, r, L). The bands 28/30 assembly traces used to assert
    ``construct: x==8 mod 18`` for one fixed pair (Q-DSL W4, W5).
    """
    g = math.gcd(m1, m2)
    if (b - a) % g:
        raise ValueError(f"incompatible CRT pair x=={a} mod {m1}, x=={b} mod {m2}")
    lcm = m1 * m2 // g
    d = (b - a) % m2
    m1g, dg, ng = m1 // g, d // g, m2 // g
    inverse = pow(m1g, -1, ng)
    t0 = dg * inverse % ng
    x0 = a + m1 * t0
    # Four lines: the assembly stages that cite this merge sit near the 512-token ceiling.
    gate = f"gcd({m1},{m2})={g} ∣ {d}" + (f" → {m1g}t≡{dg} mod {ng}" if g > 1 else " ✓")
    lines = [
        _step(f"rw: x={a}+{m1}t → {m1}t≡{d} mod {m2}", "rw"),
        _step(f"gate: {gate}", "gate"),
        _step(f"inv: {m1g}⁻¹≡{inverse} mod {ng} → t≡{dg}·{inverse}≡{t0}", "inv"),
        _step(f"construct: x={a}+{m1}·{t0}={x0} → x=={x0} mod {lcm}", "construct"),
    ]
    assert x0 % m1 == a and x0 % m2 == b and 0 <= x0 < lcm
    return tuple(lines), x0, lcm


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(Path.cwd()))
    except ValueError:
        return str(path)


def _formal_artifact_step(name: str, status: str = "verified") -> ReasoningStep:
    """Cite a pinned Lean artifact by path/hash, reporting its real status.

    ``status`` must reflect what the referenced fixture actually says (see
    ``src/olympiad_data/certification/formal_artifacts.py`` -- the offline
    validator recomputes the file's sha256 and rejects a mismatch, so this
    line can never claim a status the pinned artifact doesn't have).
    """
    artifact_path = (
        Path(__file__).resolve().parents[1]
        / "certification"
        / "fixtures"
        / "lean"
        / name
    )
    # 2026-09-04: the path and the 64-hex sha256 left the trace (pipeline
    # metadata, and the path carried a stale stage index); the validator reads
    # them from cert_payload via `_formal_artifact_reference`. This line is
    # excluded from the fixtures' problem_fingerprint, so nothing re-pins.
    del artifact_path
    return _step(f"formal_artifact: backend=lean4; status={status}", "formal_artifact")


def _formal_artifact_reference(name: str) -> dict:
    """``{"path", "sha256", "backend"}`` for ``cert_payload["formal_artifacts"]``."""
    artifact_path = (
        Path(__file__).resolve().parents[1]
        / "certification"
        / "fixtures"
        / "lean"
        / name
    )
    return {
        "path": _display_path(artifact_path),
        "sha256": _sha256_file(artifact_path),
        "backend": "lean4",
    }


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _leaf_question(rng: random.Random, title: str, action: str, surface: str) -> str:
    """Compact frame bank for fixed-content ledger/assembly/artifact substages.

    `surface` is the brace-free 'k=v; k=v' rendering of the case's declared
    givens (coordinates, moduli, markers, lane, etc.) — every variant below
    threads it in so the answer can be recomputed from the question alone;
    only the phrasing rotates.
    """
    capitalized = action[0].upper() + action[1:]
    return _question(
        rng,
        (
            "{title}: {action}. Data: {surface}.",
            "{capitalized}, completing {title}. Data: {surface}.",
            "For {title} ({surface}), {action}.",
            "Complete {title} by {action}. Data: {surface}.",
            "Audit {title} ({surface}), then {action}.",
            "{capitalized} after the dependency ledger is checked. Data: {surface}.",
            "Use the checked proof state ({surface}) to {action}.",
            "Close {title} once the leaf legality is explicit. Data: {surface}.",
            "Verify the declared dependencies ({surface}), then {action}.",
            "Finish {title} from the certified leaf ledger. Data: {surface}.",
            "Record the final assembly move for {title} ({surface}).",
            "Check the proof-state handoff ({surface}) before you {action}.",
            "{capitalized} with every referenced leaf already declared. Data: {surface}.",
            "Use the compact certificate for {title} ({surface}) to finish.",
            "Confirm the validator leaf ({surface}), then {action}.",
            "Complete the target proof state for {title}. Data: {surface}.",
        ),
        title=title,
        action=action,
        capitalized=capitalized,
        surface=surface,
    )


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    domain: Domain
    strategy: str
    cue: str
    problem_types: tuple[str, ...]
    builder: Callable[["_Spec", str, random.Random], Problem]


class _CapstoneBase(ProblemGenerator):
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

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        # Determinism contract: prefer an explicit ``_rng`` (the curriculum loader
        # passes one per problem); otherwise honor a ``seed`` kwarg so
        # ``generate(seed=N)`` is reproducible. Falling back to the global
        # ``random`` only when neither is given. Before the 28.14/28.15 DecideFix
        # every capstone answer was constant, so seed was silently ignored; a
        # genuine per-instance branch now requires seed to actually seed.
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


# ===========================================================================
# 17.8-17.15 route-then-execute rewrite (family_17 §3.8).
# Each substage folds onto an executed family: the answer is the numeric
# outcome of carrying out the recognized opening; the tempting illegal move is
# rejected in a gate ✗ line. Shared arithmetic + oracle live in
# strategy_routes.py / certification/oracles/mixed.py (same infra as 17.1-7).
# ===========================================================================


def _exec_problem(
    spec: _Spec,
    selected: str,
    *,
    route: str,
    distractor: str,
    inputs: dict,
    question: str,
    given: str,
    goal: str,
    steps: tuple[tuple[str, str], ...],
    answer: str,
    numeric: float | None,
) -> Problem:
    trace = Trace(question, max_lines=12).given(given).goal(goal).route(route)
    trace.gate(f"{steps[0][1]} ✗ {distractor}")
    for op, payload in steps[1:]:
        trace.atom(op, payload)
    trace.answer(answer)
    payload = encode_cert_payload(
        {"family": "stage17_route", "stage": spec.stage, "route": route, "distractor": distractor, "inputs": inputs}
    )
    return Problem(
        question_template=question,
        steps=trace.build(),
        answer=answer,
        stage=spec.stage,
        domain=spec.domain,
        problem_type=selected,
        difficulty=1.0,
        numeric_answer=numeric,
        symbolic_answer=answer,
        cert_payload=payload,
    )


def _s17_8(spec, selected, rng):  # AM-GM vs Jensen (convexity unchecked)
    root = rng.choice((1, 2, 3, 5, 6, 10, 12, 20, 50)) if selected != "edge" else rng.choice((1, 100))
    k = root * root
    answer, numeric = recompute("am_gm", {"k": k})
    q = _question(
        rng,
        (
            "For $x>0$, minimize ${k}/x+x$. Jensen needs a convexity check you have not done — carry out the legal opening.",
            "$x>0$: is $\\min\\,({k}/x+x)$ a Jensen or AM-GM problem? Run the legal one and give the minimum.",
            "Minimize ${k}/x+x$ over $x>0$ using the theorem whose preconditions hold; give the value.",
            "Open $\\min\\,({k}/x+x)$ ($x>0$) with the legal inequality and report the minimum.",
            "Compute $\\min_{{x>0}}({k}/x+x)$ after rejecting the theorem with an unchecked precondition.",
        ),
        k=_fmt(k),
    )
    steps = (
        ("gate", "convexity unchecked"),
        ("use", f"am_gm: {_fmt(k)}/x+x ≥ 2√{_fmt(k)}"),
        ("eval", f"2√{_fmt(k)}=2·{_fmt(root)}={answer}"),
        ("check", f"{_fmt(k)}/{_fmt(root)}+{_fmt(root)}={answer}"),
    )
    return _exec_problem(spec, selected, route="am_gm", distractor="jensen", inputs={"k": k},
                         question=q, given=f"x>0; f={_fmt(k)}/x+x", goal=f"min {_fmt(k)}/x+x",
                         steps=steps, answer=answer, numeric=numeric)


def _s17_9(spec, selected, rng):  # degenerate-parameter linear solve
    k = rng.choice((2, 3, 5, 7, 10))
    a = rng.choice((k,) * 1 + tuple(v for v in (0, 1, 4, 5, 6, 8, 11, 20) if v != k)) if selected == "edge" else rng.choice(tuple(v for v in (0, 1, 4, 5, 6, 8, 11, 20, 50) if v != k))
    denom = a - k
    d = rng.choice((6, 12, 30, 60, 100)) if denom == 0 else denom * rng.choice((-3, -1, 2, 4, 7))
    answer, numeric = recompute("degenerate_linear", {"a": a, "k": k, "d": d})
    q = _question(
        rng,
        (
            "Solve $(a-{k})x={d}$ for $a={a}$; state the degenerate $a$ if it fails.",
            "For $a={a}$, solve $(a-{k})x={d}$ and give $x$ (or `none` when degenerate).",
            "Divide only after the gate: solve $(a-{k})x={d}$ at $a={a}$.",
            "Report $x$ solving $(a-{k})x={d}$ with $a={a}$, rejecting a blind divide.",
            "Given $a={a}$, carry out the legal opening for $(a-{k})x={d}$ and give $x$.",
        ),
        a=_fmt(a), k=_fmt(k), d=_fmt(d),
    )
    if denom == 0:
        steps = (
            ("gate", f"{_fmt(a)}−{_fmt(k)}=0"),
            ("eval", f"0·x={_fmt(d)} → no solution"),
            ("check", f"{_fmt(a)}−{_fmt(k)}=0 ⇒ degenerate"),
        )
    else:
        steps = (
            ("gate", f"{_fmt(a)}−{_fmt(k)}={_fmt(denom)}≠0"),
            ("eval", f"x={_fmt(d)}÷{_fmt(denom)}={answer}"),
            ("check", f"{_fmt(denom)}·{answer}={_fmt(d)}"),
        )
    return _exec_problem(spec, selected, route="degenerate_linear", distractor="blind_divide",
                         inputs={"a": a, "k": k, "d": d}, question=q,
                         given=f"(a−{_fmt(k)})x={_fmt(d)}; a={_fmt(a)}", goal="x",
                         steps=steps, answer=answer, numeric=numeric)


def _s17_10(spec, selected, rng):  # inverse mod vs CRT (single congruence)
    m = rng.choice((7, 9, 11, 13, 5)) if selected != "edge" else rng.choice((5, 13))
    c = rng.choice([v for v in range(2, m) if math.gcd(v, m) == 1])
    d = rng.randrange(m)
    answer, numeric = recompute("inverse_mod", {"c": c, "d": d, "m": m})
    inv = pow(c, -1, m)
    q = _question(
        rng,
        (
            "Solve ${c}x\\equiv {d}\\pmod {m}$ — inverse or CRT? Check the gcd gate and give $x$.",
            "For ${c}x\\equiv {d}\\pmod {m}$, run the legal opening (single modulus) and report $x$.",
            "Give $x$ with ${c}x\\equiv {d}\\pmod {m}$ after the gcd gate.",
            "One congruence ${c}x\\equiv {d}\\pmod {m}$: pick inverse over CRT and compute $x$.",
            "Compute $x\\in\\{{0,…,{m1}\\}}$ with ${c}x\\equiv {d}\\pmod {m}$.",
        ),
        c=_fmt(c), d=_fmt(d), m=_fmt(m), m1=_fmt(m - 1),
    )
    steps = (
        ("gate", f"\\gcd({_fmt(c)},{_fmt(m)})=1"),
        ("inv", f"{_fmt(c)}·{_fmt(inv)}≡1 mod {_fmt(m)}"),
        ("eval", f"x={_fmt(d)}·{_fmt(inv)} mod {_fmt(m)}={answer}"),
        ("check", f"{_fmt(c)}·{answer} mod {_fmt(m)}={_fmt(d)}"),
    )
    return _exec_problem(spec, selected, route="inverse_mod", distractor="crt",
                         inputs={"c": c, "d": d, "m": m}, question=q,
                         given=f"{_fmt(c)}x≡{_fmt(d)} mod {_fmt(m)}", goal="x",
                         steps=steps, answer=answer, numeric=numeric)


def _s17_11(spec, selected, rng):  # counting method: direct vs recurrence
    route = rng.choice(("direct_count_subsets", "recurrence_tiling"))
    distractor = "recurrence_tiling" if route == "direct_count_subsets" else "direct_count_subsets"
    if route == "direct_count_subsets":
        n = rng.choice((2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)) if selected != "edge" else rng.choice((2, 13))
        answer, numeric = recompute(route, {"n": n})
        inputs = {"n": n}
        q = _question(
            rng,
            (
                "How many subsets does a {n}-element set have? Independent choices — pick the method and execute it.",
                "Count subsets of a {n}-element set; choose direct counting over a recurrence and give the number.",
                "A {n}-element set: run the legal counting opening and report #subsets.",
                "Give #subsets of a size-{n} set after choosing direct counting.",
                "Report the subset count of a {n}-element set using the independent-choice method.",
            ),
            n=_fmt(n),
        )
        steps = (
            ("gate", "choices independent"),
            ("use", f"product_rule: #=2^{_fmt(n)}"),
            ("eval", f"2^{_fmt(n)}={answer}"),
            ("check", f"2·2^{_fmt(n - 1)}={answer}"),
        )
        given, goal = f"|S|={_fmt(n)}", "#subsets"
    else:
        n = rng.choice((3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16)) if selected != "edge" else rng.choice((3, 16))
        answer, numeric = recompute(route, {"n": n})
        inputs = {"n": n}
        chain = [1, 2]
        for _ in range(n - 2):
            chain.append(chain[-1] + chain[-2])
        q = _question(
            rng,
            (
                "Tilings of a length-{n} board by monomers and dominoes: state depends on prefix — pick the method and execute it.",
                "Count monomer/domino tilings of a $1×{n}$ board; choose a recurrence over direct counting and give the total.",
                "A $1×{n}$ board tiled by sizes 1,2: run the legal opening and report the count.",
                "Give the number of tilings of a length-{n} board using the recurrence method.",
                "Report monomer/domino tilings of a $1×{n}$ board after choosing a recurrence.",
            ),
            n=_fmt(n),
        )
        steps = (
            ("gate", "state prefix-dependent"),
            ("rw", "T(k)=T(k−1)+T(k−2); T(1)=1, T(2)=2"),
            ("eval", f"T({_fmt(n)})={_fmt(chain[-2])}+{_fmt(chain[-3])}={answer}"),
            ("check", f"{_fmt(chain[-2])}+{_fmt(chain[-3])}={answer}"),
        )
        given, goal = f"board 1×{_fmt(n)}, tiles {{1,2}}", f"T({_fmt(n)})"
    return _exec_problem(spec, selected, route=route, distractor=distractor, inputs=inputs,
                         question=q, given=given, goal=goal, steps=steps, answer=answer, numeric=numeric)


def _s17_12(spec, selected, rng):  # FE first substitution: chain vs inner
    c = rng.choice((0, 1, 2, 5, 10, 99, 100)) if selected != "edge" else rng.choice((0, 100))
    d = rng.choice((1, 2, 3, 5, 7, 10))
    k = rng.choice((1, 2, 3, 4, 5, 6, 10))
    answer, numeric = recompute("chain_substitution", {"c": c, "d": d, "k": k})
    q = _question(
        rng,
        (
            "$f(x+1)=f(x)+{d}$, $f(0)={c}$; find $f({k})$ — which first substitution? Carry it out.",
            "Given $f(x+1)=f(x)+{d}$ and $f(0)={c}$, run the chain substitution and give $f({k})$.",
            "Compute $f({k})$ for $f(x+1)=f(x)+{d}$, $f(0)={c}$ using the telescoping opening.",
            "$f(0)={c}$, $f(x+1)=f(x)+{d}$: choose the chain over an inner substitution and give $f({k})$.",
            "Report $f({k})$ when $f(x+1)=f(x)+{d}$ and $f(0)={c}$.",
        ),
        c=_fmt(c), d=_fmt(d), k=_fmt(k),
    )
    steps = (
        ("gate", "step constant"),
        ("rw", f"f(n)=f(0)+{_fmt(d)}n"),
        ("eval", f"f({_fmt(k)})={_fmt(c)}+{_fmt(d)}·{_fmt(k)}={answer}"),
        ("check", f"{_fmt(c)}+{_fmt(d * k)}={answer}"),
    )
    return _exec_problem(spec, selected, route="chain_substitution", distractor="inner_substitution",
                         inputs={"c": c, "d": d, "k": k}, question=q,
                         given=f"f(x+1)=f(x)+{_fmt(d)}; f(0)={_fmt(c)}", goal=f"f({_fmt(k)})",
                         steps=steps, answer=answer, numeric=numeric)


def _s17_13(spec, selected, rng):  # power of a point vs coordinate bash
    pd = rng.choice((2, 3, 4, 6, 9, 12)) if selected != "edge" else rng.choice((1, 20))
    pc = rng.choice((2, 3, 4, 6, 8))
    prod = pc * pd  # = PA*PB
    # factor prod into PA*PB with PA<=PB
    pa = rng.choice([v for v in range(1, math.isqrt(prod) + 1) if prod % v == 0])
    pb = prod // pa
    answer, numeric = recompute("power_of_point", {"PA": pa, "PB": pb, "PC": pc})
    q = _question(
        rng,
        (
            "$P$ outside a circle: secant meets it at distances $PA={pa}$, $PB={pb}$; another secant has $PC={pc}$. Find $PD$.",
            "Power of a point at external $P$: $PA={pa}$, $PB={pb}$, $PC={pc}$. Compute $PD$.",
            "From $P$ outside, $PA·PB=PC·PD$ with $PA={pa}$, $PB={pb}$, $PC={pc}$; give $PD$.",
            "$P$ outside a circle, $PA={pa}$, $PB={pb}$, $PC={pc}$: run power-of-a-point and report $PD$.",
            "Use the external point relation ($PA={pa}$, $PB={pb}$, $PC={pc}$) to find $PD$.",
        ),
        pa=_fmt(pa), pb=_fmt(pb), pc=_fmt(pc),
    )
    steps = (
        ("gate", "P outside"),
        ("use", f"power_of_point: {_fmt(pa)}·{_fmt(pb)}={_fmt(pc)}·PD"),
        ("eval", f"PD={_fmt(prod)}÷{_fmt(pc)}={answer}"),
        ("check", f"{_fmt(pc)}·{answer}={_fmt(prod)}"),
    )
    return _exec_problem(spec, selected, route="power_of_point", distractor="coordinate_distance",
                         inputs={"PA": pa, "PB": pb, "PC": pc}, question=q,
                         given=f"P outside; PA={_fmt(pa)}, PB={_fmt(pb)}, PC={_fmt(pc)}", goal="PD",
                         steps=steps, answer=answer, numeric=numeric)


_PYTHAG_14 = ((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15))


def _s17_14(spec, selected, rng):  # coordinate (metric) vs synthetic (angle)
    route = rng.choice(("coordinate_distance", "synthetic_cyclic"))
    distractor = "synthetic_cyclic" if route == "coordinate_distance" else "coordinate_distance"
    if route == "coordinate_distance":
        dx, dy, _d = rng.choice(_PYTHAG_14)
        scale = rng.choice((1, 2, 3, 5)) if selected != "edge" else rng.choice((1, 5))
        dx, dy = dx * scale, dy * scale
        answer, numeric = recompute(route, {"dx": dx, "dy": dy})
        inputs = {"dx": dx, "dy": dy}
        q = _question(
            rng,
            (
                "$A=(0,0)$, $B=({dx},{dy})$: metric target — coordinate or synthetic? Compute $AB$.",
                "Find $AB$ for $A=(0,0)$, $B=({dx},{dy})$ using the coordinate opening.",
                "Metric target with $A=(0,0)$, $B=({dx},{dy})$: run coordinates and give $AB$.",
                "Compute the distance $AB$ where $A=(0,0)$, $B=({dx},{dy})$.",
                "Report $|AB|$ for $A=(0,0)$, $B=({dx},{dy})$ after choosing coordinates.",
            ),
            dx=_fmt(dx), dy=_fmt(dy),
        )
        steps = (
            ("gate", "target metric"),
            ("eval", f"AB^2={dx}^2+{dy}^2={_fmt(dx * dx + dy * dy)}"),
            ("eval", f"AB=√{_fmt(dx * dx + dy * dy)}={answer}"),
            ("check", f"{answer}^2={_fmt(dx * dx + dy * dy)}"),
        )
        given, goal = f"A=(0,0), B=({dx},{dy})", "AB"
    else:
        angle = rng.choice((20, 30, 45, 60, 72, 80, 100, 120, 135, 150)) if selected != "edge" else rng.choice((10, 160))
        answer, numeric = recompute(route, {"angle": angle})
        inputs = {"angle": angle}
        q = _question(
            rng,
            (
                "Cyclic $ABCD$, $\\angle A={angle}°$: angle target — coordinate or synthetic? Find $\\angle C$.",
                "For cyclic $ABCD$ with $\\angle A={angle}°$, run the synthetic opening and give $\\angle C$.",
                "Angle target in cyclic $ABCD$ ($\\angle A={angle}°$): report $\\angle C$.",
                "Compute $\\angle C$ in cyclic $ABCD$ with $\\angle A={angle}°$.",
                "Give the opposite angle $\\angle C$ for cyclic $ABCD$, $\\angle A={angle}°$.",
            ),
            angle=_fmt(angle),
        )
        steps = (
            ("gate", "target angle"),
            ("use", "cyclic_opposite: ∠A+∠C=180"),
            ("eval", f"∠C=180−{_fmt(angle)}={answer}"),
            ("check", f"{_fmt(angle)}+{answer}=180"),
        )
        given, goal = f"cyclic(ABCD), ∠A={_fmt(angle)}", "∠C"
    return _exec_problem(spec, selected, route=route, distractor=distractor, inputs=inputs,
                         question=q, given=given, goal=goal, steps=steps, answer=answer, numeric=numeric)


def _s17_15(spec, selected, rng):  # two-move plan: complete two squares then bound
    h1 = rng.choice((-5, -3, -1, 1, 3, 5)) if selected != "edge" else rng.choice((-50, 50))
    h2 = rng.choice((-5, -3, -1, 1, 3, 5)) if selected != "edge" else rng.choice((-50, 50))
    b, e = 2 * h1, 2 * h2
    m1 = rng.choice((0, 1, 4, 13))
    m2 = rng.choice((0, 1, 6, 31))
    c, f = m1 + h1 * h1, m2 + h2 * h2
    answer, numeric = recompute("two_square_min", {"b": b, "c": c, "e": e, "f": f})
    qx = _quad_capstone(b, c, "x")
    qy = _quad_capstone(e, f, "y")
    q = _question(
        rng,
        (
            "Minimize $({qx})+({qy})$ over all reals: a two-move plan (complete each square, then bound). Give the minimum.",
            "Find $\\min\\,[({qx})+({qy})]$ by completing both squares and bounding each.",
            "Two-move plan: minimize $({qx})+({qy})$ and report the value.",
            "Compute the minimum of $({qx})+({qy})$ over the reals via completing both squares.",
            "Give $\\min\\,[({qx})+({qy})]$ after the two-square opening.",
        ),
        qx=qx, qy=qy,
    )
    steps = (
        ("gate", "single square insufficient"),
        ("rw", f"{qx} = {_vertex_capstone(h1, m1, 'x')}"),
        ("rw", f"{qy} = {_vertex_capstone(h2, m2, 'y')}"),
        ("eval", f"min = {_fmt(m1)}+{_fmt(m2)}={answer}"),
        ("check", f"{_fmt(m1)}+{_fmt(m2)}={answer}"),
    )
    return _exec_problem(spec, selected, route="two_square_min", distractor="bound",
                         inputs={"b": b, "c": c, "e": e, "f": f}, question=q,
                         given=f"P=({qx})+({qy})", goal="min P",
                         steps=steps, answer=answer, numeric=numeric)


def _quad_capstone(b: int, c: int, var: str) -> str:
    parts = [f"{var}^2"]
    if b != 0:
        parts.append(f"{'+' if b >= 0 else '−'} {_fmt(abs(b))}{var}")
    if c != 0:
        parts.append(f"{'+' if c >= 0 else '−'} {_fmt(abs(c))}")
    return " ".join(parts)


def _vertex_capstone(h: int, m: int, var: str) -> str:
    inner = var if h == 0 else f"{var} {'+' if h >= 0 else '−'} {_fmt(abs(h))}"
    tail = "" if m == 0 else f" {'+' if m >= 0 else '−'} {_fmt(abs(m))}"
    return f"({inner})^2{tail}"


_STAGE17_EXEC = {
    "17.8": _s17_8, "17.9": _s17_9, "17.10": _s17_10, "17.11": _s17_11,
    "17.12": _s17_12, "17.13": _s17_13, "17.14": _s17_14, "17.15": _s17_15,
}


def _recognition_builder(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    builder = _STAGE17_EXEC.get(spec.stage)
    if builder is not None:
        return builder(spec, selected, rng)
    raise ValueError(
        f"stage {spec.stage!r} is routed to _recognition_builder but has no "
        f"executed-route builder; family_17 migrated 17.8-17.15 to _STAGE17_EXEC"
    )


def _residue_set(modulus: int) -> str:
    return "{" + ",".join(str(r) for r in range(modulus)) + "}"


def _formalization_builder(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    """Stage 18.9-18.16 capstone ledgers (band-B family-18 rewrite).

    Every substage grounds its question in the actual sampled data, promotes the
    COMPUTED value into the answer (no more constant 'proof state normalized' /
    'proof leaf assembled' / 'assembled' status strings), varies the previously
    frozen parameters (CRT pair, branch modulus, coordinates), and uses a compact
    'use:' tactic token instead of the deleted signals:/legal_transform: prose.
    Each oracle-parsed surface is preserved exactly so certification stays C2.
    """
    edge = selected == "edge"

    if spec.stage == "18.9":
        # theorem-precondition ledger -> cyclic opposite angle: angle_C = 180 - angle_A
        angle_a = rng.choice((18, 27, 36, 45, 63, 72, 81, 99, 108, 117)) if not edge else rng.choice((15, 165))
        angle_c = 180 - angle_a
        steps = (
            _step(f"given: cyclic(ABCD); angle_A={angle_a} deg", "given"),
            _step("goal: angle_C via checked cyclic-opposite precondition", "goal"),
            _step("use: cyclic_opposite", "use"),
            _step(
                "precondition_check: id=PC_ledger theorem=cyclic_opposite_angles "
                "required={domain,predicate,nondegenerate}; known={domain,predicate,nondegenerate}",
                "precondition_check",
            ),
            _step("claim: P0 cyclic quadrilateral, opposite angles supplementary", "claim"),
            _step(f"eval: angle_C=180-{angle_a}={angle_c}", "eval"),
            _step(f"lemma: L1 cyclic_opposite gives angle_A+angle_C=180 [{angle_a}+{angle_c}=180]", "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step("assemble: target <- {L1}", "assemble"),
            _step(f"check: deps={{L1}}; angle_C={angle_c}; branches_exhaustive=single", "check"),
            _step(f"answer: {angle_c}", "answer"),
        )
        question = _question(
            rng,
            (
                "Cyclic quadrilateral $ABCD$ has $\\angle A={a}^\\circ$. Certify the precondition, then find $\\angle C$.",
                "In cyclic $ABCD$, $\\angle A={a}^\\circ$; check the cyclic-opposite precondition and give $\\angle C$.",
                "Given cyclic $ABCD$ with $\\angle A={a}^\\circ$, compute the supplementary opposite angle $\\angle C$.",
                "Verify the theorem preconditions for cyclic $ABCD$ ($\\angle A={a}^\\circ$) and report $\\angle C$.",
            ),
            a=angle_a,
        )
        return _problem(question=question, steps=steps, answer=str(angle_c), spec=spec, problem_type=selected, numeric_answer=float(angle_c))

    if spec.stage == "18.10":
        modulus = rng.choice((2, 3, 4, 6))
        residues = _residue_set(modulus)
        steps = (
            _step(f"given: integer n; residue cases mod {modulus}", "given"),
            _step(f"goal: checked exhaustive branch-coverage atom mod {modulus}", "goal"),
            _step("use: branch_exhaustive", "use"),
            _step(f"claim: P0 n:Int; cases mod {modulus}", "claim"),
            _step(f"branch_exhaustive: modulus={modulus} residues={residues}", "branch_exhaustive"),
            _step(f"prove_leaf: L_cases branch_coverage modulus={modulus} residues={residues}", "prove_leaf"),
            _step(f"verified_by: L_cases <- branch_exhaustive:modulus={modulus},residues={residues}", "verified_by"),
            _step(f"check: residues={residues} mod {modulus}", "check"),
            _step(f"answer: {residues}", "answer"),
        )
        question = _question(
            rng,
            (
                "Certify the exhaustive residue branch-coverage atom for an integer $n$ mod {m}; report the partition.",
                "Declare the residue cases mod {m} that cover every integer and check exhaustiveness.",
                "Build the finite branch-coverage leaf mod {m} and give the residue partition.",
                "Emit the {m}-way residue partition of the integers and certify coverage.",
            ),
            m=modulus,
        )
        return _problem(question=question, steps=steps, answer=residues, spec=spec, problem_type=selected)

    if spec.stage in {"18.11", "18.12"}:
        # exact inequality-gap leaf; 18.12 folds in the equality edge (a=b -> gap 0)
        a = rng.choice((2, 3, 7, 10, 13, 26, 100)) if not edge else rng.choice((1, 100))
        # Equality-attainment edge (a=b, gap 0) on 1 draw in 8: at 1 in 2 it made
        # 0 the answer of ~51% of 18.12 draws (Q-DSL W4), a guessable constant.
        if spec.stage == "18.12" and rng.random() < 0.125:
            b = a  # equality-attainment edge: minimum gap 0 is attained at a=b
        else:
            b = rng.choice((1, 4, 6, 25))
        if b > a:
            a, b = b, a
        gap = (a - b) * (a - b)
        equality = "a=b" if a == b else "a!=b"
        steps = (
            _step(f"given: a={_fmt(a)}, b={_fmt(b)}, domain=positive", "given"),
            _step("goal: exact inequality-gap proof-state atom", "goal"),
            _step("use: inequality_gap", "use"),
            _step(f"claim: P0 a={_fmt(a)},b={_fmt(b)}; domain=positive", "claim"),
            _step(f"eval: (a-b)^2=({_fmt(a)}-{_fmt(b)})^2={_fmt(gap)}", "eval"),
            _step(f"prove_leaf: L_gap inequality_gap value=(a-b)^2={_fmt(gap)} equality={equality}", "prove_leaf"),
            _step("verified_by: L_gap <- algebra_inequality_gap", "verified_by"),
            _step(f"check: {_fmt(a)}^2+{_fmt(b)}^2-2*{_fmt(a)}*{_fmt(b)}={_fmt(gap)}", "check"),
            _step(f"answer: {_fmt(gap)}", "answer"),
        )
        action = (
            "compute the attained minimum gap and its equality witness"
            if spec.stage == "18.12"
            else "compute the exact square gap"
        )
        question = _question(
            rng,
            (
                "For positive $a={a}$, $b={b}$, {action} in $a^2+b^2\\ge 2ab$.",
                "Verify the inequality-gap leaf for $a={a}$, $b={b}$; {action}.",
                "Given $a={a}$, $b={b}$ (positive), {action}.",
                "Certify the exact gap $(a-b)^2$ for $a={a}$, $b={b}$; {action}.",
            ),
            a=_fmt(a),
            b=_fmt(b),
            action=action,
        )
        return _problem(question=question, steps=steps, answer=_fmt(gap), spec=spec, problem_type=selected, numeric_answer=float(gap))

    if spec.stage == "18.13":
        dx = rng.choice((3, 5, 8, 9, 12, 20)) if not edge else rng.choice((99, 100))
        dy = rng.choice((4, 6, 7, 15, 24)) if not edge else rng.choice((99, 100))
        dist2 = dx * dx + dy * dy
        steps = (
            _step(f"given: A=(0,0), B=({dx},{dy})", "given"),
            _step("goal: recompute AB^2 predicate", "goal"),
            _step("use: coordinate_distance", "use"),
            _step(f"claim: P0 A=(0,0),B=({dx},{dy})", "claim"),
            _step(f"claim: L_dist=AB^2={dx}^2+{dy}^2", "claim"),
            _step("prove_leaf: L_dist coordinate_distance", "prove_leaf"),
            _step("verified_by: L_dist <- geometry_coordinate_distance", "verified_by"),
            _step(f"check: AB^2={dist2}", "check"),
            _step(f"answer: {dist2}", "answer"),
        )
        question = _question(
            rng,
            (
                "Certify the coordinate predicate $AB^2$ for $A=(0,0)$, $B=({dx},{dy})$.",
                "Compute the squared-distance leaf for $A=(0,0)$, $B=({dx},{dy})$ before the theorem step.",
                "Repair the dependency by proving $AB^2$ for $B=({dx},{dy})$ (anchor origin).",
                "Verify the metric predicate $AB^2$ for $B=({dx},{dy})$ anchored at $(0,0)$.",
            ),
            dx=dx,
            dy=dy,
        )
        return _problem(
            question=question,
            steps=steps,
            answer=str(dist2),
            spec=spec,
            problem_type=selected,
            numeric_answer=float(dist2),
        )

    if spec.stage == "18.14":
        # CRT compatibility: sample x0, derive compatible congruences, merge = x0 mod lcm
        m1, m2 = rng.sample((5, 6, 7, 8, 9, 11), 2)
        x0 = rng.randint(0, m1 * m2)
        a, b = x0 % m1, x0 % m2
        g = math.gcd(m1, m2)
        lcm = m1 * m2 // g
        merged = x0 % lcm
        answer = f"{merged} mod {lcm}"
        steps = (
            _step(f"given: x=={a} mod {m1}, x=={b} mod {m2}", "given"),
            _step("goal: merge to x mod lcm", "goal"),
            _step("use: crt", "use"),
            _step(f"claim: P0 moduli > 1 and gcd({m1},{m2})={g} divides {b}-{a}", "claim"),
            _step(f"construct: x=={merged} mod {lcm}", "construct"),
            _step("prove_leaf: L_crt nt_crt_pair", "prove_leaf"),
            _step("verified_by: L_crt <- nt_crt_pair", "verified_by"),
            _step(f"check: {merged} mod {m1}={a}, {merged} mod {m2}={b}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        question = _question(
            rng,
            (
                "Merge $x\\equiv {a}\\pmod{{{m1}}}$ and $x\\equiv {b}\\pmod{{{m2}}}$; give the CRT residue class.",
                "Certify CRT compatibility of $x\\equiv {a}\\pmod{{{m1}}}$, $x\\equiv {b}\\pmod{{{m2}}}$ and report $x$ mod lcm.",
                "Solve the congruence pair $x\\equiv {a}\\pmod{{{m1}}}$, $x\\equiv {b}\\pmod{{{m2}}}$.",
                "Find the combined residue class for $x\\equiv {a}\\ ({m1})$, $x\\equiv {b}\\ ({m2})$.",
            ),
            a=a,
            b=b,
            m1=m1,
            m2=m2,
        )
        return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)

    if spec.stage == "18.15":
        # lean-shaped formal atoms; also normalize a linear inequality to its bound
        coeff = rng.choice((2, 3, 4, 5, 6)) if not edge else rng.choice((3, 7))
        quotient = rng.choice((-8, -4, -1, 0, 2, 5, 9)) if not edge else rng.choice((-12, 10))
        intercept = -coeff * quotient  # coeff*x + intercept >= 0  <=>  x >= quotient... see below
        # coeff*x + intercept >= 0  <=>  x >= -intercept/coeff = quotient
        bound = quotient
        answer = f"x>={bound}"
        steps = (
            _step(f"given: {coeff}x{'+' if intercept >= 0 else '-'}{abs(intercept)} >= 0; x in Int", "given"),
            _step("goal: normalize to x bound", "goal"),
            _step("use: normalize", "use"),
            _step("normalize: vars={x:Int}; hypotheses={H1}; target=T", "normalize"),
            _step(f"claim: H1={coeff}x{'+' if intercept >= 0 else '-'}{abs(intercept)}>=0", "claim"),
            _step(f"eval: x >= {-intercept}/{coeff} = {bound}", "eval"),
            _step(f"check: {coeff}*{bound}{'+' if intercept >= 0 else '-'}{abs(intercept)}={coeff * bound + intercept}>=0", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        question = _question(
            rng,
            (
                "Normalize $ {c}x{sgn}{ic} \\ge 0$ over the integers to Lean-shaped atoms and solve for the bound on $x$.",
                "Produce formalization-ready atoms for $ {c}x{sgn}{ic}\\ge 0$ and give the solved bound.",
                "Convert $ {c}x{sgn}{ic}\\ge 0$ into typed atoms (vars/hypotheses/target) and report $x$'s bound.",
                "Emit the normalized proof state for $ {c}x{sgn}{ic}\\ge 0$; give the bound on $x$.",
            ),
            c=coeff,
            sgn="+" if intercept >= 0 else "-",
            ic=abs(intercept),
        )
        return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)

    if spec.stage == "18.16":
        modulus = rng.choice((2, 3, 4, 6))
        residues = _residue_set(modulus)
        steps = (
            _step(f"given: integer n; residue cases mod {modulus}", "given"),
            _step("goal: assemble target <- {L_cases}", "goal"),
            _step("use: proof_assembly", "use"),
            _step(f"claim: P0 n:Int; cases mod {modulus}", "claim"),
            _step(f"branch_exhaustive: modulus={modulus}; residues={residues}", "branch_exhaustive"),
            _step(f"lemma: L_cases residues={residues} mod {modulus}", "lemma"),
            _step("depends_on: L_cases <- {P0}", "depends_on"),
            _step(f"verified_by: L_cases <- branch_exhaustive:modulus={modulus},residues={residues}", "verified_by"),
            _step("assemble: target <- {L_cases}", "assemble"),
            _step(f"check: deps={{L_cases}}; residues={residues}; branches_exhaustive=single", "check"),
            _step(f"answer: {residues}", "answer"),
        )
        question = _question(
            rng,
            (
                "Assemble the checked residue branch leaf mod {m} into the target; report the partition.",
                "Join the verified branch-coverage leaf mod {m} to the proof target and give the residue set.",
                "From the checked branch leaf mod {m}, assemble the dependency-checked proof; report the partition.",
                "Assemble the target from the certified residue leaf mod {m}.",
            ),
            m=modulus,
        )
        return _problem(question=question, steps=steps, answer=residues, spec=spec, problem_type=selected)

    raise ValueError(f"stage {spec.stage!r} is not a formalization-bridge substage (18.9-18.16)")


def _assembly_builder(spec: _Spec, selected: str, rng: random.Random) -> Problem:
    edge = selected == "edge"
    a = rng.choice((0, 1, 9, 10, 99, 100, 999, 1_000, 99_999, 100_000)) if edge else rng.randint(2, 80)
    b = rng.choice((1, 2, 10, 100, 1_000, 10_000)) if edge else rng.randint(2, 80)
    answer = "assembled"
    if spec.stage == "19.17":
        # 2026-07-20 CollapseFix: sample the coordinate witness so the derived
        # nondegeneracy value area2(A,B,C)=bx*cy varies (was frozen 1 -> constant
        # 'theorem_repair'). The repair leaf's coordinate witness IS the
        # deliverable; question states the coords (grounded); numeric_answer
        # guards a tampered value (the theorem-repair oracle checks structure,
        # not the answer).
        bx = rng.choice((10, 100, 1_000)) if edge else rng.randint(1, 9)
        cy = rng.choice((10, 100, 1_000)) if edge else rng.randint(1, 9)
        area2 = bx * cy
        answer = str(area2)
        steps = (
            _step(
                f"given: theorem_context=cyclic_quad; true={{cyclic}}; A=(0,0), B=({bx},0), C=(0,{cy}); missing={{nondegenerate}}",
                "given",
            ),
            _step("goal: reject RJ_bad; derive R_non; apply cyclic_opposite_angles", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 cyclic(ABCD); A=(0,0),B=({bx},0),C=(0,{cy})", "claim"),
            _step(
                "reject: id=RJ_bad theorem=cyclic_opposite_angles "
                "required={cyclic,nondegenerate} known={cyclic} "
                "missing_preconditions={nondegenerate}",
                "reject",
            ),
            _step("first_move: derive R_non before assemble", "first_move"),
            _step("claim: R_non repair_leaf supplies={nondegenerate}", "claim"),
            _step(f"derive_property: R_non nondegenerate from area2(A,B,C)={bx}*{cy}={area2}", "derive_property"),
            _step(
                "precondition_check: id=PC_repaired theorem=cyclic_opposite_angles "
                "required={cyclic,nondegenerate} known={cyclic} role=accepted repair_leaf=R_non",
                "precondition_check",
            ),
            _step(
                "apply_theorem: theorem=cyclic_opposite_angles check=PC_repaired",
                "apply_theorem",
            ),
            _step("check_fit: repair_lemma_unblocks_theorem", "check_fit"),
            _step(f"answer: {area2}", "answer"),
        )
        question = _question(
            rng,
            (
                "{title}: reject the shortcut, then certify nondegeneracy of A=(0,0), B=({bx},0), C=(0,{cy}) via area2 before the theorem is used.",
                "Reject the invalid theorem shortcut (lane={lane}); give the area2 nondegeneracy witness for B=({bx},0), C=(0,{cy}).",
                "Audit the lane={lane} repair path for A=(0,0), B=({bx},0), C=(0,{cy}); report area2.",
                "Repair the missing nondegeneracy precondition for B=({bx},0), C=(0,{cy}) and give area2(A,B,C).",
                "Patch the proof state so the theorem is legal for A=(0,0), B=({bx},0), C=(0,{cy}); report the area2 witness.",
                "Choose the repair leaf (lane={lane}) for B=({bx},0), C=(0,{cy}); give area2(A,B,C).",
                "Check the rejected shortcut, then record the coordinate-backed repair area2 for B=({bx},0), C=(0,{cy}).",
                "Complete the precondition repair for the cyclic angle target on A=(0,0), B=({bx},0), C=(0,{cy}); give area2.",
            ),
            title=spec.title,
            lane=selected.replace("_", " "),
            bx=bx,
            cy=cy,
        )
        return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected, numeric_answer=float(area2))

    if spec.stage == "19.18":
        slope = rng.choice((999, 1_000, 9_999, 10_000, 99_999, 100_000)) if edge else rng.randint(1_000, 9_999)
        target = rng.choice((99, 100, 999, 1_000)) if edge else rng.randint(100, 999)
        intercept = rng.choice((0, 1, 999, 1_000)) if edge else rng.randint(10, 999)
        product = slope * target
        value = product + intercept
        # 2026-07-20 CollapseFix: route the recomputed long-arithmetic value
        # into the 10x answer channel (was the constant 'proof leaf assembled').
        answer = _fmt(value)
        steps = (
            _step(f"given: preconditions={{P0}}; f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}", "given"),
            _step("goal: assemble target <- {L_value,L_gate}", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}", "claim"),
            _step(f"derive_property: product={_fmt(slope)}*{_fmt(target)}={_fmt(product)}", "derive_property"),
            _step(f"derive_property: value={_fmt(product)}+{_fmt(intercept)}={_fmt(value)}", "derive_property"),
            _step(f"prove_leaf: L_value affine_value f(x)={_fmt(slope)}x+{_fmt(intercept)} target={_fmt(target)} value={_fmt(value)}", "prove_leaf"),
            _step(f"lemma: L_value {_fmt(slope)}*{_fmt(target)}+{_fmt(intercept)}={_fmt(value)}", "lemma"),
            _step("depends_on: L_value <- {P0}", "depends_on"),
            _step("verified_by: L_value <- algebra_affine_value", "verified_by"),
            _step("branch_exhaustive: modulus=1; residues={0}", "branch_exhaustive"),
            _step("lemma: L_gate modulus=1; residues={0}", "lemma"),
            _step("depends_on: L_gate <- {P0,L_value}", "depends_on"),
            _step("verified_by: L_gate <- branch_exhaustive:modulus=1,residues={0}", "verified_by"),
            _step("assemble: target <- {L_value,L_gate}", "assemble"),
            _step("check: deps={L_value,L_gate}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Long High-SNR Numeric Trace",
                "assemble the checked large arithmetic leaf",
                surface=f"f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(value),
        )

    if spec.stage == "19.10":
        slope = a or 1
        intercept = b
        target = abs(a) + 1
        value = slope * target + intercept
        # 2026-07-20 CollapseFix: the 10x answer channel carried the constant
        # status string 'proof leaf assembled' while the actual recomputed
        # affine value sat only in the trace. Route the computed deliverable
        # into the answer (numeric_answer guards a tampered value).
        answer = _fmt(value)
        steps = (
            _step(f"given: preconditions={{P0}}; affine candidate f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}", "given"),
            _step("goal: assemble target <- {L_aff}", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}", "claim"),
            _step(f"prove_leaf: L_aff affine_value f(x)={_fmt(slope)}x+{_fmt(intercept)} target={_fmt(target)} value={_fmt(value)}", "prove_leaf"),
            _step(f"lemma: L_aff f({_fmt(target)})={_fmt(value)}", "lemma"),
            _step("depends_on: L_aff <- {P0}", "depends_on"),
            _step("verified_by: L_aff <- algebra_affine_value", "verified_by"),
            _step("assemble: target <- {L_aff}", "assemble"),
            _step("check: deps={L_aff}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Multi-Lemma Algebra Assembly",
                "assemble the checked affine leaf",
                surface=f"f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(value),
        )

    if spec.stage == "19.11":
        left = abs(a) + 1
        right = abs(b) + 1
        gap = (left - right) * (left - right)
        equality = "a=b" if left == right else "a!=b"
        # 2026-07-20 CollapseFix: route the recomputed (a-b)^2 gap into the 10x
        # answer channel (was the constant 'proof leaf assembled').
        answer = _fmt(gap)
        steps = (
            _step(f"given: preconditions={{P0}}; a={_fmt(left)}, b={_fmt(right)}, domain=positive", "given"),
            _step("goal: assemble target <- {L_gap}", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 a={_fmt(left)},b={_fmt(right)}; domain=positive", "claim"),
            _step(f"prove_leaf: L_gap inequality_gap value=(a-b)^2={_fmt(gap)} equality={equality}", "prove_leaf"),
            _step(f"lemma: L_gap (a-b)^2={_fmt(gap)}", "lemma"),
            _step("depends_on: L_gap <- {P0}", "depends_on"),
            _step("verified_by: L_gap <- algebra_inequality_gap", "verified_by"),
            _step("assemble: target <- {L_gap}", "assemble"),
            _step("check: deps={L_gap}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Multi-Lemma Inequality Assembly",
                "assemble the checked gap leaf",
                surface=f"a={_fmt(left)}, b={_fmt(right)}, domain=positive",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(gap),
        )

    if spec.stage == "19.12":
        # 2026-07-20 CollapseFix: sample the linear FE candidate f(x)=s*x+i so
        # the recurrence f(x+1)=f(x)+s and the routed image vary (was frozen
        # f(x)=2x+1 -> constant 'assembled'). fe_semantics recomputes the
        # candidate on the witnesses; the image list is the deliverable.
        s = rng.choice((5, 6)) if edge else rng.choice((2, 3, 4, 5))
        i = rng.choice((9, 10)) if edge else rng.choice((1, 2, 3, 5, 7))
        image = [s * x + i for x in range(3)]
        codomain = "{" + ",".join(str(v) for v in sorted(set(image))) + "}"
        answer = "[" + ",".join(str(v) for v in image) + "]"
        steps = (
            _step(f"given: preconditions={{P0}}; domain finite={{0,1,2}}; codomain finite={codomain}", "given"),
            _step("goal: assemble target <- {L_fe,L_cases}", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step("domain: finite={0,1,2}", "domain"),
            _step(f"codomain: finite={codomain}", "codomain"),
            _step(f"claim: P0 domain={{0,1,2}}; codomain={codomain}", "claim"),
            _step(f"prove_leaf: fe_candidate candidate=f(x)={s}x+{i} equation=f(x+1)=f(x)+{s} witness_set={{0,1}} boundary=finite_witness_only", "prove_leaf"),
            _step("substitute: x=0..1; depends={P0}", "substitute"),
            _step(f"lemma: L_fe candidate f(x)={s}x+{i}", "lemma"),
            _step("depends_on: L_fe <- {P0}", "depends_on"),
            _step("verified_by: L_fe <- fe_semantics", "verified_by"),
            _step("lemma: L_cases witness_set={0,1}", "lemma"),
            _step("depends_on: L_cases <- {P0,L_fe}", "depends_on"),
            _step("verified_by: L_cases <- branch_exhaustive:modulus=2,residues={0,1}", "verified_by"),
            _step("assemble: target <- {L_fe,L_cases}", "assemble"),
            _step("check: deps={L_fe,L_cases}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Multi-Lemma FE Assembly",
                "assemble the checked finite witness leaf",
                surface=f"domain=(0,1,2), codomain={codomain}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
        )

    if spec.stage == "19.13":
        angle = rng.choice((100, 120, 135, 150, 170)) if edge else rng.choice((30, 45, 60, 90, 99, 100))
        opposite = 180 - angle
        # 2026-07-20 CollapseFix: route the recomputed opposite angle into the
        # 10x answer channel (was the constant 'assembled').
        answer = _fmt(opposite)
        steps = (
            _step(f"given: preconditions={{P0}}; P0:ABCD cyclic; angle_A={_fmt(angle)}, angle_C={_fmt(opposite)}", "given"),
            _step("goal: assemble the checked cyclic_opposite_angles geometry leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 cyclic(ABCD); angle_A={_fmt(angle)},angle_C={_fmt(opposite)}", "claim"),
            _step(f"derive_property: cyclic_opposite_angles angle_A+angle_C={_fmt(angle)}+{_fmt(opposite)}=180", "derive_property"),
            _step("lemma: L_angle cyclic opposite-angle sum is recomputable", "lemma"),
            _step("depends_on: L_angle <- {P0}", "depends_on"),
            _step("verified_by: L_angle <- geometry_cyclic_angle_relation", "verified_by"),
            _step("branch: theorem application has a single nondegenerate cyclic-angle case", "branch"),
            _step("branch_exhaustive: modulus=1; residues={0}", "branch_exhaustive"),
            _step("lemma: L_gate modulus=1; residues={0}", "lemma"),
            _step("depends_on: L_gate <- {P0,L_angle}", "depends_on"),
            _step("verified_by: L_gate <- branch_exhaustive:modulus=1,residues={0}", "verified_by"),
            _step("assemble: target <- {L_angle,L_gate}", "assemble"),
            _step("check: final cyclic_opposite_angles=180", "check"),
            _step("check: deps={L_angle,L_gate}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Multi-Lemma Geometry Assembly",
                "assemble the checked cyclic-angle leaf",
                surface=f"ABCD cyclic; angle_A={_fmt(angle)}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(opposite),
        )

    if spec.stage == "19.14":
        # 2026-07-20 CollapseFix: sample the congruence pair so the merged
        # residue varies (was frozen '8 mod 18'). Dropped the single-leaf
        # assemble: liturgy so this is an honest single CRT leaf and nt_crt_pair
        # PINS the answer (a proof-assembly trace makes the CRT oracle skip the
        # answer check, leaving it unverified). Stays C2.
        a, m1, b, m2, merged, lcm = draw_compatible_crt_pair(rng)
        g = math.gcd(m1, m2)
        answer = f"{merged} mod {lcm}"
        steps = (
            _step(f"given: preconditions={{P0}}; x=={a} mod {m1}, x=={b} mod {m2}", "given"),
            _step("goal: recompute the exact recurrence-to-congruence handoff leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 m1={m1},m2={m2}; gcd={g}", "claim"),
            _step(f"lemma: L_crt x≡{merged} mod {lcm}", "lemma"),
            _step("depends_on: L_crt <- {P0}", "depends_on"),
            _step(f"construct: x=={merged} mod {lcm}", "construct"),
            _step("verified_by: L_crt <- nt_crt_pair", "verified_by"),
            _step(f"check: {merged} mod {m1}={a}, {merged} mod {m2}={b}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Recurrence to Congruence",
                "recompute the checked CRT leaf",
                surface=f"x=={a} mod {m1}, x=={b} mod {m2}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
        )

    if spec.stage == "19.15":
        # 2026-07-20 CollapseFix: sample the case-split modulus so the residue
        # partition (the genuine deliverable of a finite-case coverage proof)
        # varies (was the constant 'assembled'). Mirrors the branch-coverage
        # ledger 18.16; branch_exhaustive pins the answer. Stays C2.
        modulus = rng.choice((4, 6)) if edge else rng.choice((2, 3, 4, 6))
        residues = _residue_set(modulus)
        answer = residues
        steps = (
            _step(f"given: preconditions={{P0}}; n:Int; cases mod {modulus}", "given"),
            _step("goal: recompute the exact finite-case coverage leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 n:Int; cases mod {modulus}", "claim"),
            _step(f"branch_exhaustive: modulus={modulus} residues={residues}", "branch_exhaustive"),
            _step(f"prove_leaf: L_cases branch_coverage modulus={modulus} residues={residues}", "prove_leaf"),
            _step(f"verified_by: L_cases <- branch_exhaustive:modulus={modulus},residues={residues}", "verified_by"),
            _step(f"check: residues={residues} mod {modulus}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Combinatorics Assembly",
                "assemble the checked finite-case leaf",
                surface=f"integer parameter; construction residue cases mod {modulus}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
        )

    if spec.stage == "19.16":
        # 2026-07-20 CollapseFix: sample B so the assembled AB^2 target varies
        # (was frozen 25). Genuine 2-leaf C3 (distance + CRT) preserved.
        dx, dy, dist2 = _coord_case(edge, rng)
        answer = _fmt(dist2)
        steps = (
            _step(f"given: preconditions={{P0}}; A=(0,0), B=({dx},{dy}); x==2 mod 6, x==8 mod 9", "given"),
            _step("goal: assemble target <- {L_dist,L_crt}", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 A=(0,0),B=({dx},{dy}); AB^2={dx}^2+{dy}^2; x≡2 mod 6,x≡8 mod 9", "claim"),
            _step("lemma: L_dist AB^2 recompute", "lemma"),
            _step("depends_on: L_dist <- {P0}", "depends_on"),
            _step("verified_by: L_dist <- geometry_coordinate_distance", "verified_by"),
            _step("lemma: L_crt x≡8 mod 18", "lemma"),
            _step("depends_on: L_crt <- {P0}", "depends_on"),
            _step("construct: x==8 mod 18", "construct"),
            _step("verified_by: L_crt <- nt_crt_pair", "verified_by"),
            _step("assemble: target <- {L_dist,L_crt}", "assemble"),
            _step(f"check: AB^2={_fmt(dist2)}", "check"),
            _step("check: deps={L_dist,L_crt}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Number Theory Assembly",
                "join checked metric and CRT leaves",
                surface=f"A=(0,0), B=({dx},{dy}); x==2 mod 6, x==8 mod 9",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(dist2),
        )

    if spec.stage == "28.1":
        slope = a or 1
        intercept = b
        target = a + b
        value = slope * target + intercept
        # Honest single-leaf proof (2026-07-20 reclassification, the maintainer policy):
        # ONE independently-recomputed algebra leaf (algebra_affine_value). C3
        # requires >=2 genuine leaves; forcing the assemble: liturgy here made
        # _requires_proof_assembly_level demand an unreachable C3 (required C3,
        # achieved C2 -> uncertifiable). Dropped lemma/depends_on/assemble; the
        # 10x answer channel now carries the recomputed value (was constant).
        answer = _fmt(value)
        steps = (
            _step(f"given: affine candidate f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}", "given"),
            _step("goal: recompute the exact affine-value leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}", "claim"),
            _step(f"prove_leaf: L1 affine_value f(x)={_fmt(slope)}x+{_fmt(intercept)} target={_fmt(target)} value={_fmt(value)}", "prove_leaf"),
            _step("verified_by: L1 <- algebra_affine_value", "verified_by"),
            _step(f"check: final value={_fmt(value)}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Algebra Proof Leaf",
                "recompute the checked affine-value leaf",
                surface=f"f(x)={_fmt(slope)}x+{_fmt(intercept)}; target={_fmt(target)}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(value),
        )

    if spec.stage == "28.2":
        left = abs(a) + 1
        right = abs(b) + 1
        gap = (left - right) * (left - right)
        equality = "a=b" if left == right else "a!=b"
        # Honest single-leaf proof (2026-07-20 reclassification): ONE
        # independently-recomputed inequality leaf (algebra_inequality_gap).
        # Dropped the assemble: liturgy that forced an unreachable C3; the 10x
        # answer channel now carries the recomputed (a-b)^2 gap (was constant).
        answer = _fmt(gap)
        steps = (
            _step(f"given: a={_fmt(left)}, b={_fmt(right)}, domain=positive", "given"),
            _step("goal: recompute the exact nonnegative-gap leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 a={_fmt(left)},b={_fmt(right)}; domain=positive", "claim"),
            _step(f"prove_leaf: L1 inequality_gap value=(a-b)^2={_fmt(gap)} equality={equality}", "prove_leaf"),
            _step("verified_by: L1 <- algebra_inequality_gap", "verified_by"),
            _step(f"check: final gap=(a-b)^2={_fmt(gap)}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Inequality Proof Leaf",
                "recompute the checked gap-and-equality leaf",
                surface=f"a={_fmt(left)}, b={_fmt(right)}, domain=positive",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(gap),
        )

    if spec.stage == "28.3":
        # Honest single-leaf proof (2026-07-20 reclassification): the fe_semantics
        # leaf ALREADY verifies the candidate on the full finite domain
        # (witness_set={0,1,2}, boundary=exhaustive_finite_domain), so the former
        # L2 "all substitutions consumed" branch was redundant/decorative (nothing
        # depended on it -> not load-bearing -> not a genuine 2nd leaf). Dropped
        # the L2 apparatus + assemble: liturgy that forced an unreachable C3;
        # certifies at honest C2 off the single fe_semantics recompute.
        # 2026-07-20 CollapseFix: sample the linear candidate f(x)=s*x+i so the
        # exhausted finite-domain image varies (was frozen f(x)=2x+1 ->
        # constant 'assembled'). The image list is the deliverable.
        s = rng.choice((5, 6)) if edge else rng.choice((2, 3, 4, 5))
        i = rng.choice((9, 10)) if edge else rng.choice((1, 2, 3, 5, 7))
        image = [s * x + i for x in range(3)]
        codomain = "{" + ",".join(str(v) for v in sorted(set(image))) + "}"
        answer = "[" + ",".join(str(v) for v in image) + "]"
        steps = (
            _step(f"given: domain finite={{0,1,2}}; codomain finite={codomain}", "given"),
            _step("goal: recompute the exhaustive finite-domain functional-equation leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step("domain: finite={0,1,2}", "domain"),
            _step(f"codomain: finite={codomain}", "codomain"),
            _step(f"claim: P0 domain={{0,1,2}}; codomain={codomain}", "claim"),
            _step(f"prove_leaf: fe_candidate candidate=f(x)={s}x+{i} equation=f(x)={s}x+{i} witness_set={{0,1,2}} boundary=exhaustive_finite_domain", "prove_leaf"),
            _step("substitute: x=0..2; depends={P0}", "substitute"),
            _step("verified_by: L1 <- fe_semantics", "verified_by"),
            _step("check: final fe_candidate exhausts finite domain {0,1,2}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Functional Equation Proof Leaf",
                "recompute the exhaustive finite-domain leaf",
                surface=f"domain=(0,1,2), codomain={codomain}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
        )

    if spec.stage == "28.4":
        # 2026-07-20 CollapseFix: sample the congruence pair so the merged
        # residue varies (was frozen '8 mod 18'). Single CRT leaf (no assemble:)
        # -> nt_crt_pair pins the answer. Stays C2.
        a, m1, b, m2, merged, lcm = draw_compatible_crt_pair(rng)
        g = math.gcd(m1, m2)
        answer = f"{merged} mod {lcm}"
        steps = (
            _step(f"given: x=={a} mod {m1}, x=={b} mod {m2}", "given"),
            _step("goal: recompute the exact non-coprime CRT leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 m1={m1},m2={m2}; gcd={g}", "claim"),
            _step(f"lemma: L1 x≡{merged} mod {lcm}", "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step(f"construct: x=={merged} mod {lcm}", "construct"),
            _step("verified_by: L1 <- nt_crt_pair", "verified_by"),
            _step(f"check: final x=={merged} mod {lcm}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Number Theory Proof Leaf",
                "recompute the checked CRT leaf",
                surface=f"x=={a} mod {m1}, x=={b} mod {m2}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
        )

    if spec.stage == "28.5":
        # 2026-07-20 CollapseFix: sample B so AB^2 varies (was frozen 25).
        dx, dy, dist2 = _coord_case(edge, rng)
        answer = _fmt(dist2)
        steps = (
            _step(f"given: A=(0,0), B=({dx},{dy})", "given"),
            _step("goal: recompute the exact coordinate-distance leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 A=(0,0),B=({dx},{dy}); AB^2={dx}^2+{dy}^2", "claim"),
            _step("lemma: L1 squared-distance leaf is recomputable", "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step("verified_by: L1 <- geometry_coordinate_distance", "verified_by"),
            _step(f"check: AB^2={_fmt(dist2)}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Geometry Proof Leaf",
                "recompute the checked coordinate leaf",
                surface=f"A=(0,0), B=({dx},{dy})",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(dist2),
        )

    if spec.stage == "28.6":
        # 2026-07-20 CollapseFix: sample vertices/degree so the edge count
        # varies (was frozen vertices=8,degree=2 -> constant 8). degree*vertices
        # must be even for a regular graph to exist.
        if edge:
            vertices, degree = rng.choice(((6, 2), (4, 2), (10, 4), (100, 2)))
        else:
            vertices = rng.choice((5, 6, 7, 8, 9, 10, 12))
            degree = rng.choice((2, 4)) if vertices % 2 else rng.choice((2, 3, 4))
        count = vertices * degree // 2
        answer = str(count)
        steps = (
            _step(f"given: vertices={vertices}, degree={degree}", "given"),
            _step("goal: recompute the exact regular-graph count leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 vertices={vertices},degree={degree}", "claim"),
            _step(f"lemma: L1 regular graph edges={vertices}·{degree}/2={count} degree sum", "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step(f"count_total: edges={count}", "count_total"),
            _step("verified_by: L1 <- combinatorics_exact_count", "verified_by"),
            _step(f"check: final edges={count}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Combinatorics Proof Leaf",
                "recompute the checked graph-count leaf",
                surface=f"vertices={vertices}, degree={degree}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(count),
        )

    if spec.stage in {"28.7", "28.8"}:
        # 2026-07-20 CollapseFix: sample B so the assembled AB^2 target varies.
        # 2026-11-06 (Q-DSL W4): the CRT pair was the constant x==2 mod 6, x==8 mod 9
        # with an asserted merge, and the question never named the target. The pair is
        # drawn, the merge is computed line by line, and the question names AB^2.
        # Genuine C3: distance + CRT (+ the parity branch leaf in 28.8).
        three = spec.stage == "28.8"
        dx, dy, dist2 = _coord_case(edge, rng)
        if three and dy > 1_000:
            # The three-leaf trace with the computed CRT merge and the AB^2 eval does not fit
            # 512 tokens at y_B=100,000; the edge lane keeps its large-magnitude border at 1,000.
            dy = 1_000
            dist2 = dx * dx + dy * dy
        a, m1, b, m2, _merged, _lcm = draw_compatible_crt_pair(rng)
        crt_lines, merged, lcm = crt_merge_lines(a, m1, b, m2)
        answer = _fmt(dist2)
        leaves = "{L1,L2,L3}" if three else "{L1,L2}"
        steps = (
            _step(f"given: A=(0,0), B=({dx},{dy}); x=={a} mod {m1}, x=={b} mod {m2}", "given"),
            _step(f"goal: AB^2 <- assemble {leaves}", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 A=(0,0),B=({dx},{dy}); AB^2={dx}^2+{dy}^2", "claim"),
            _step("lemma: L1 AB^2", "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step("verified_by: L1 <- geometry_coordinate_distance", "verified_by"),
            _step("lemma: L2 crt merge", "lemma"),
            _step("depends_on: L2 <- {P0}", "depends_on"),
            *crt_lines,
            _step("verified_by: L2 <- nt_crt_pair", "verified_by"),
            *((
                _step("lemma: L3 modulus=2; residues={0,1}", "lemma"),
                _step("depends_on: L3 <- {P0}", "depends_on"),
                _step("branch_exhaustive: modulus=2; residues={0,1}", "branch_exhaustive"),
                _step("verified_by: L3 <- branch_exhaustive:modulus=2,residues={0,1}", "verified_by"),
            ) if three else ()),
            _step(f"eval: AB^2={_fmt(dx * dx)}+{_fmt(dy * dy)}={_fmt(dist2)}", "eval"),
            _step(f"assemble: target <- {leaves}", "assemble"),
            _step(f"check: AB^2={_fmt(dist2)}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        title = "Three-Domain Proof Assembly" if three else "Two-Domain Proof Assembly"
        action = (
            "join checked geometry, CRT, and branch leaves" if three
            else "join checked geometry and CRT leaves"
        )
        question = _leaf_question(
            rng, title, action, surface=f"A=(0,0), B=({dx},{dy}); x=={a} mod {m1}, x=={b} mod {m2}"
        ) + " Give AB^2."
        return _problem(
            question=question,
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(dist2),
        )

    if spec.stage == "28.9":
        # 2026-07-20 CollapseFix: sample the two distinct case-split moduli so the
        # combined coverage period lcm(m1,m2) varies (was frozen mod 2 & mod 3 ->
        # constant 'assembled'). Two genuine load-bearing branch leaves are
        # preserved (C3); numeric_answer guards the routed lcm; question states
        # the moduli (grounded).
        m1, m2 = sorted(rng.sample((2, 3, 5, 7), 2))
        r1 = "{" + ",".join(str(r) for r in range(m1)) + "}"
        r2 = "{" + ",".join(str(r) for r in range(m2)) + "}"
        period = m1 * m2 // math.gcd(m1, m2)
        answer = str(period)
        steps = (
            _step(f"given: preconditions={{P0}}; integer parameter; case moduli {m1} and {m2}", "given"),
            _step("goal: assemble target <- {L1,L2}", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 n:Int; mod {m1},mod {m2}", "claim"),
            _step(f"branch: residue r mod {m1}", "branch"),
            _step(f"lemma: L1 residues={r1} mod {m1}", "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step(f"branch_exhaustive: modulus={m1}; residues={r1}", "branch_exhaustive"),
            _step(f"verified_by: L1 <- branch_exhaustive:modulus={m1},residues={r1}", "verified_by"),
            _step(f"branch: residue s mod {m2}", "branch"),
            _step(f"lemma: L2 residues={r2} mod {m2}", "lemma"),
            _step("depends_on: L2 <- {P0}", "depends_on"),
            _step(f"branch_exhaustive: modulus={m2}; residues={r2}", "branch_exhaustive"),
            _step(f"verified_by: L2 <- branch_exhaustive:modulus={m2},residues={r2}", "verified_by"),
            _step("assemble: target <- {L1,L2}", "assemble"),
            _step(f"check: deps={{L1,L2}}; lcm({m1},{m2})={period}; branches_exhaustive=single", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        question = _question(
            rng,
            (
                "{title}: certify the residue case coverage over mod {m1} and mod {m2}; give the combined period.",
                "Assemble the branch-coverage leaves for {title} (mod {m1}, mod {m2}) and report lcm({m1},{m2}).",
                "Check that the case split over mod {m1} and mod {m2} covers every integer; give the coverage period.",
                "Close {title} after the mod-{m1} and mod-{m2} ledgers are checked; report lcm({m1},{m2}).",
                "Verify the lane={lane} residue partitions (mod {m1}, mod {m2}) and give the combined period.",
                "Use the declared dependency graph to finish {title} over mod {m1}, mod {m2}; report lcm({m1},{m2}).",
                "Audit every case leaf for {title} (mod {m1}, mod {m2}), then give the coverage period.",
                "Record the exhaustive-case proof state for lane={lane} over mod {m1}, mod {m2}; report lcm({m1},{m2}).",
            ),
            title=spec.title,
            m1=m1,
            m2=m2,
            lane=selected.replace("_", " "),
        )
        return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected, numeric_answer=float(period))

    if spec.stage == "28.10":
        # 2026-07-20 CollapseFix: sample the modulus M and a non-residue target T
        # so the refuted congruence x^2==T mod M and the square-residue table
        # vary (was frozen x^2==3 mod 7 -> constant 'contradiction assembled').
        # The routed deliverable is |QR(M)|, the count of quadratic residues mod
        # M (a real sub-computation of the refutation); numeric_answer guards it.
        # Genuine 2-leaf C3 (branch coverage + QR refutation) is preserved.
        modulus = rng.choice((5, 13)) if edge else rng.choice((5, 7, 11, 13))
        squares = sorted({(i * i) % modulus for i in range(modulus)})
        target = rng.choice([t for t in range(modulus) if t not in squares])
        qr_count = len(squares)
        residues_str = "{" + ",".join(str(r) for r in squares) + "}"
        cover_str = "{" + ",".join(str(r) for r in range(modulus)) + "}"
        answer = str(qr_count)
        steps = (
            _step(f"given: preconditions={{P0,H}}; P0:x integer; H:x^2=={target} mod {modulus}", "given"),
            _step("goal: assemble contradiction <- {L_cases,L_qr}", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step("claim: P0 x:Int", "claim"),
            _step(f"claim: H assumed false branch x^2=={target} mod {modulus}", "claim"),
            _step(f"branch: x mod {modulus} in {cover_str}", "branch"),
            _step(f"branch_exhaustive: modulus={modulus}; residues={cover_str}", "branch_exhaustive"),
            _step(f"lemma: L_cases residue classes modulo {modulus} cover every integer", "lemma"),
            _step("depends_on: L_cases <- {P0}", "depends_on"),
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
            question=_leaf_question(
                rng,
                "Contradiction Heavy Proof",
                f"refute x^2=={target} mod {modulus} and count the quadratic residues",
                surface=f"x integer; x^2=={target} mod {modulus}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(qr_count),
        )

    if spec.stage == "28.11":
        # 2026-07-20 CollapseFix: sample (R,d) so the inversion image radius
        # R^2/(2d) varies (was frozen R=6,d=3 -> constant 6). Pairs chosen so
        # 2d | R^2 (integer image radius) and d < R (O outside the line's disk).
        if edge:
            radius_r, dist_d = rng.choice(((10, 1), (10, 5), (12, 2)))
        else:
            radius_r, dist_d = rng.choice(((6, 3), (6, 1), (4, 1), (4, 2), (8, 1), (8, 2), (8, 4), (10, 5), (6, 2), (12, 3)))
        image = radius_r * radius_r // (2 * dist_d)
        answer = _fmt(image)
        steps = (
            _step(f"given: inversion(O,R={radius_r}), line l with dist(O,l)={dist_d}", "given"),
            _step("goal: recompute R^2/(2d) construction leaf", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 inversion(O,R={radius_r}); dist(O,l)={dist_d}", "claim"),
            _step("gate: O notin line(l)", "gate"),
            _step(f"lemma: L1 inversion R^2/(2d)={radius_r}^2/(2·{dist_d})={image}", "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step(f"derive_property: equation=R^2/(2d)={radius_r}^2/(2*{dist_d})={image}", "derive_property"),
            _step("verified_by: L1 <- geometry_inversion_formula", "verified_by"),
            _step(f"check: final image_radius={image}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Construction Proof Leaf",
                "recompute the checked inversion leaf",
                surface=f"inversion(O,R={radius_r}), line l with dist(O,l)={dist_d}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(image),
        )

    if spec.stage == "28.12":
        # 2026-07-20 CollapseFix: after rejecting the distractor (ptolemy, which
        # needs side_lengths), the ACCEPTED theorem (cyclic_opposite_angles) is
        # executed on a sampled angle_A to compute angle_C=180-angle_A. That
        # computed angle is the deliverable (was the constant verdict string).
        # The distractor-rejection oracle checks the reject/accept structure;
        # numeric_answer guards the routed angle.
        angle_a = rng.choice((15, 165)) if edge else rng.choice((30, 36, 45, 54, 60, 72, 81, 99, 108, 117))
        angle_c = 180 - angle_a
        answer = str(angle_c)
        steps = (
            _step(
                f"given: preconditions={{P0}}; cyclic=true; nondegenerate=true; side_lengths=false; angle_A={angle_a}",
                "given",
            ),
            _step("goal: reject RJ_bad; apply cyclic_opposite_angles; angle_C=180-angle_A", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step("claim: P0 cyclic(ABCD); nondegenerate", "claim"),
            _step(
                "reject: id=RJ_bad theorem=ptolemy "
                "required={cyclic,side_lengths} known={cyclic} "
                "missing_preconditions={side_lengths}",
                "reject",
            ),
            _step(
                "precondition_check: id=PC_accept theorem=cyclic_opposite_angles "
                "required={cyclic,nondegenerate} known={cyclic,nondegenerate} role=accepted",
                "precondition_check",
            ),
            _step(
                "apply_theorem: theorem=cyclic_opposite_angles check=PC_accept",
                "apply_theorem",
            ),
            _step(f"eval: angle_C=180-{angle_a}={angle_c}", "eval"),
            _step("lemma: L1 theorem accept=cyclic_opposite_angles; reject=ptolemy", "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step("verified_by: L1 <- theorem_distractor_rejection", "verified_by"),
            _step(f"check: final distractor=rejected; accepted=cyclic_opposite_angles; angle_C={angle_c}", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Theorem-Distractor Rejection Leaf",
                "reject the side-length distractor and give angle_C",
                surface=f"cyclic=true; nondegenerate=true; side_lengths=false; angle_A={angle_a}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(angle_c),
        )

    if spec.stage == "28.13":
        # 2026-07-20 CollapseFix: sample the coordinate witness so the derived
        # nondegeneracy value area2(A,B,C)=bx*cy varies (was frozen 1 -> constant
        # verdict string). numeric_answer guards a tampered value.
        bx = rng.choice((10, 100, 1_000)) if edge else rng.randint(1, 9)
        cy = rng.choice((10, 100, 1_000)) if edge else rng.randint(1, 9)
        area2 = bx * cy
        answer = str(area2)
        steps = (
            _step(
                f"given: preconditions={{P0}}; cyclic=true; A=(0,0), B=({bx},0), C=(0,{cy}), D=(-{bx},0); nondegenerate initially absent",
                "given",
            ),
            _step("goal: derive R_non; apply cyclic_opposite_angles", "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 cyclic(ABCD); A=(0,0),B=({bx},0),C=(0,{cy})", "claim"),
            _step("claim: R_non repair_leaf supplies={nondegenerate}", "claim"),
            _step(f"derive_property: R_non nondegenerate from area2(A,B,C)={bx}*{cy}={area2}", "derive_property"),
            _step(
                "precondition_check: id=PC_repaired theorem=cyclic_opposite_angles "
                "required={cyclic,nondegenerate} known={cyclic} repair_leaf=R_non",
                "precondition_check",
            ),
            _step(
                "apply_theorem: theorem=cyclic_opposite_angles check=PC_repaired",
                "apply_theorem",
            ),
            _step("lemma: L1 apply cyclic_opposite_angles after R_non", "lemma"),
            _step("depends_on: L1 <- {P0,R_non}", "depends_on"),
            _step("verified_by: L1 <- theorem_dependency_repair", "verified_by"),
            _step("check: final theorem_applied_after=nondegenerate_repair", "check"),
            _step(f"answer: {answer}", "answer"),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Proof Repair / Missing Lemma Leaf",
                "give the area2 nondegeneracy witness that repairs the theorem",
                surface=f"cyclic=true; A=(0,0), B=({bx},0), C=(0,{cy})",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            numeric_answer=float(area2),
        )

    if spec.stage == "28.14":
        # 2026-07-23 DecideFix: the target theorem itself is now drawn true/false
        # (~50/50) so the kernel-status answer is a genuine accept/reject bit
        # instead of the frozen "kernel checked". The false target is a real
        # Lean statement that a real `lean` invocation rejects (see the
        # `_false` fixtures + AddZeroStage24_14False.lean) -- not a fabricated
        # status string.
        is_true = rng.random() < 0.5
        artifact_lane = "edge" if selected == "edge" else "core"
        if is_true:
            answer = "kernel checked"
            status = "verified"
            target = "n+0=n"
            artifact_name = f"stage24_14_add_zero_{artifact_lane}.json"
            lemma_line = "lemma: L1 Nat.add_zero closes the target n+0=n"
        else:
            answer = "kernel rejected"
            status = "error"
            target = "n+0=n+1"
            artifact_name = f"stage24_14_add_zero_false_{artifact_lane}.json"
            lemma_line = "lemma: L1 Nat.add_zero has type n+0=n; does not close target n+0=n+1"
        # 2026-07-24 leak fix: goal + check are now IDENTICAL across lanes (the
        # goal differs only by the target=<input>, the check never carries a
        # kernel_status= verdict field). The verdict must be READ from the lemma
        # line (does add_zero close THIS target?), not copied from a goal that
        # pre-announced it or an echoed status field -- that copy path made the
        # holdout score 100% while teaching nothing. Changing the checked-lane
        # wording re-fingerprints stage24_14_add_zero_{core,edge}.json (rebuilt
        # below alongside the _false fixtures; Lean status is unchanged).
        goal_line = f"goal: report the lean4 kernel status; target={target}"
        check_line = "check: deps={L1}; branches_exhaustive=single"
        steps = (
            _step(f"given: proof_state=lean; vars={{n:Nat}}; hypotheses={{}}; target={target}", "given"),
            _step(goal_line, "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step(f"claim: P0 n:Nat; target={target}", "claim"),
            _step(lemma_line, "lemma"),
            _step("depends_on: L1 <- {P0}", "depends_on"),
            _step("assemble: target <- {L1}", "assemble"),
            _step(check_line, "check"),
            _step(f"answer: {answer}", "answer"),
            _formal_artifact_step(artifact_name, status),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "Formalization-Ready Proof State",
                "report the Lean kernel status for the add-zero target",
                surface=f"vars=(n:Nat); target={target}; lane={artifact_lane}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type=selected,
            cert_payload=encode_cert_payload(
                {"formal_artifacts": [_formal_artifact_reference(artifact_name)]}
            ),
        )

    if spec.stage == "28.15":
        # 2026-07-23 DecideFix: same drawn-target treatment as 28.14 -- the
        # multi-lemma chain either genuinely closes (a+0=c*1) or genuinely
        # fails to close (a+0=c*2, real `lean` invocation, real unsolved-goal
        # rejection; see Stage24_15FullTraceFalse.lean).
        is_true = rng.random() < 0.5
        artifact_lane = "edge" if selected == "edge" else "core"
        if is_true:
            answer = "kernel checked"
            status = "verified"
            target = "a+0=c*1"
            artifact_name = f"stage24_15_full_trace_{artifact_lane}.json"
            chain_steps = (
                _step("lemma: L_add Nat.add_zero rewrites a+0 to a", "lemma"),
                _step("depends_on: L_add <- {P0}", "depends_on"),
                _step("lemma: L_mul Nat.mul_one rewrites c*1 to c", "lemma"),
                _step("depends_on: L_mul <- {P0}", "depends_on"),
                _step("lemma: L_chain h1 and h2 rewrite a to c", "lemma"),
                _step("depends_on: L_chain <- {P0,L_add,L_mul}", "depends_on"),
            )
            assemble_line = "assemble: target <- {L_add,L_mul,L_chain}"
            check_line = "check: deps={L_add,L_mul,L_chain}; branches_exhaustive=single"
        else:
            answer = "kernel rejected"
            status = "error"
            target = "a+0=c*2"
            artifact_name = f"stage24_15_full_trace_false_{artifact_lane}.json"
            chain_steps = (
                _step("lemma: L_add Nat.add_zero rewrites a+0 to a", "lemma"),
                _step("depends_on: L_add <- {P0}", "depends_on"),
                _step("lemma: L_chain h1 and h2 rewrite a to c, leaving goal c=c*2 unsolved", "lemma"),
                _step("depends_on: L_chain <- {P0,L_add}", "depends_on"),
            )
            assemble_line = "assemble: target <- {L_add,L_chain}"
            check_line = "check: deps={L_add,L_chain}; branches_exhaustive=single"
        # 2026-07-24 leak fix (see 28.14): neutral goal identical across lanes;
        # check carries no kernel_status= verdict field. The verdict is read from
        # the lemma chain (does it close the target, or leave c=c*2 unsolved?).
        goal_line = f"goal: report the lean4 kernel status; target={target}"
        steps = (
            _step(
                f"given: proof_state=lean; vars={{a:Nat,b:Nat,c:Nat}}; hypotheses={{h1:a=b,h2:b=c}}; target={target}",
                "given",
            ),
            _step(goal_line, "goal"),
            _step(f"route: {spec.strategy}", "route"),
            _step("claim: P0 a:Nat,b:Nat,c:Nat; h1:a=b,h2:b=c", "claim"),
            *chain_steps,
            _step(assemble_line, "assemble"),
            _step(check_line, "check"),
            _step(f"answer: {answer}", "answer"),
            _formal_artifact_step(artifact_name, status),
        )
        return _problem(
            question=_leaf_question(
                rng,
                "IMO-Lite Full Trace",
                "report the Lean kernel status for the normalized equality target",
                surface=f"vars=(a:Nat,b:Nat,c:Nat); hyp=(h1:a=b,h2:b=c); target={target}; lane={artifact_lane}",
            ),
            steps=steps,
            answer=answer,
            spec=spec,
            problem_type="formal",
            cert_payload=encode_cert_payload(
                {"formal_artifacts": [_formal_artifact_reference(artifact_name)]}
            ),
        )

    check_line = (
        "check: deps={L1,L2}; branches_exhaustive={negative,zero,positive}"
        if spec.stage == "28.9"
        else "check: deps={L1,L2}; branches_exhaustive=single"
    )
    steps = (
        _step(f"given: preconditions={{P0}}; a={_fmt(a)}, b={_fmt(b)}", "given"),
        _step("goal: assemble target <- {L1,L2}", "goal"),
        _step(f"route: {spec.strategy}", "route"),
        _step("claim: P0 a,b typed", "claim"),
        _step("lemma: L1 setup", "lemma"),
        _step("depends_on: L1 <- {P0}", "depends_on"),
        _step("lemma: L2 technical", "lemma"),
        _step("depends_on: L2 <- {P0,L1}", "depends_on"),
        _step("assemble: target <- {L1,L2}", "assemble"),
        _step(check_line, "check"),
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        (
            "{title}: assemble the proof from checked leaves for a={a}, b={b}.",
            "Build the multi-lemma proof trace for {title}.",
            "Use the dependency graph to finish the capstone proof state.",
            "Close {title} after the two certified leaves are linked.",
            "Audit the dependency ledger for {title} with a={a} and b={b}.",
            "Combine the normalized setup and technical leaf for {title}.",
            "Record the capstone assembly step for the {lane} case.",
            "Verify the proof-state handoff before finishing {title}.",
            "Assemble {title} from declared lemmas without adding new facts.",
            "Use the checked leaf graph to certify the target for a={a}.",
        ),
        title=spec.title,
        a=_fmt(a),
        b=_fmt(b),
        lane=selected.replace("_", " "),
    )
    return _problem(question=question, steps=steps, answer=answer, spec=spec, problem_type=selected)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_CapstoneBase,),
        {"_spec": spec, "__module__": __name__, "__doc__": f"Generator for substage {spec.stage}."},
    )
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


_STAGE17 = (
    ("17.8", "inequality_first_move_distractors_17_8", "InequalityFirstMoveDistractorsGenerator", "Inequality Family Distractors", Domain.ALGEBRA, "theorem_recognition_mixed", "valid inequality theorem has checked domain"),
    ("17.9", "algebra_degeneracy_first_move_17_9", "AlgebraDegeneracyFirstMoveGenerator", "Algebra Degeneracy First Move", Domain.ALGEBRA, "substitution_recognition", "identity value beats blind expansion"),
    ("17.10", "nt_theorem_choice_17_10", "NtTheoremChoiceGenerator", "NT Theorem Choice", Domain.NUMBER_THEORY, "theorem_recognition_mixed", "gcd/inverse gate selects theorem"),
    ("17.11", "counting_method_choice_17_11", "CountingMethodChoiceGenerator", "Counting Method Choice", Domain.COMBINATORICS, "counting_vs_recurrence", "state dependency blocks direct count"),
    ("17.12", "functional_equation_first_substitution_17_12", "FunctionalEquationFirstSubstitutionGenerator", "Functional Equation First Substitution", Domain.ALGEBRA, "substitution_recognition", "substitution dependency suggests FE model"),
    ("17.13", "geometry_precondition_choice_17_13", "GeometryPreconditionChoiceGenerator", "Geometry Precondition Choice", Domain.GEOMETRY, "geometry_vs_algebraization", "incidence predicate suggests construction"),
    ("17.14", "geometry_auxiliary_vs_coordinate_17_14", "GeometryAuxiliaryVsCoordinateGenerator", "Coordinate vs Synthetic Choice", Domain.GEOMETRY, "geometry_vs_algebraization", "metric target selects coordinate leaf"),
    ("17.15", "two_move_plan_recognition_17_15", "TwoMovePlanRecognitionGenerator", "Two-Move Plan Recognition", Domain.COMPETITION, "domain_handoff", "first leaf exposes second domain interface"),
)

_STAGE18 = (
    ("18.9", "theorem_precondition_ledger_18_9", "TheoremPreconditionLedgerGenerator", "Theorem Precondition Ledger", Domain.COMPETITION, "lemma_dependency_graph", "preconditions before theorem use"),
    ("18.10", "branch_coverage_ledger_18_10", "BranchCoverageLedgerGenerator", "Branch Coverage Ledger", Domain.COMPETITION, "case_proof_skeleton", "finite branches must be exhaustive"),
    ("18.11", "domain_ledger_formalization_18_11", "DomainLedgerFormalizationGenerator", "Domain Ledger", Domain.ALGEBRA, "givens_goal_normalization", "domain controls legal transform"),
    ("18.12", "equality_attainability_ledger_18_12", "EqualityAttainabilityLedgerGenerator", "Equality Attainment Ledger", Domain.ALGEBRA, "algebra_leaf_verification", "equality candidate must satisfy constraints"),
    ("18.13", "dependency_repair_ledger_18_13", "DependencyRepairLedgerGenerator", "Dependency Repair Ledger", Domain.GEOMETRY, "geometry_leaf_verification", "predicate proven before theorem"),
    ("18.14", "semantic_leaf_status_18_14", "SemanticLeafStatusGenerator", "Semantic Leaf Status", Domain.NUMBER_THEORY, "algebra_leaf_verification", "modulus and gcd gates recorded"),
    ("18.15", "lean_shaped_atoms_18_15", "LeanShapedAtomsGenerator", "Formalization-Ready Atoms", Domain.COMPETITION, "claim_extraction", "typed atoms without Lean syntax"),
    ("18.16", "checked_dependency_assembly_18_16", "CheckedDependencyAssemblyGenerator", "Dependency Assembly Semantic", Domain.COMPETITION, "proof_assembly", "two or three checked leaves joined"),
)

_STAGE19 = (
    ("19.10", "algebra_multi_leaf_assembly_19_10", "AlgebraMultiLeafAssemblyGenerator", "Multi-Lemma Algebra Assembly", Domain.ALGEBRA, "proof_assembly", "two algebra leaves"),
    ("19.11", "inequality_short_proof_assembly_19_11", "InequalityShortProofAssemblyGenerator", "Multi-Lemma Inequality Assembly", Domain.ALGEBRA, "proof_assembly", "bound plus equality audit"),
    ("19.12", "fe_short_proof_assembly_19_12", "FeShortProofAssemblyGenerator", "Multi-Lemma FE Assembly", Domain.ALGEBRA, "proof_assembly", "candidate then uniqueness"),
    ("19.13", "geometry_short_proof_assembly_19_13", "GeometryShortProofAssemblyGenerator", "Multi-Lemma Geometry Assembly", Domain.GEOMETRY, "proof_assembly", "predicate then theorem"),
    ("19.14", "domain_handoff_assembly_19_14", "DomainHandoffAssemblyGenerator", "Recurrence to Congruence", Domain.NUMBER_THEORY, "domain_handoff", "recurrence leaf hands off residue"),
    ("19.15", "combinatorics_short_proof_assembly_19_15", "CombinatoricsShortProofAssemblyGenerator", "Polynomial to Divisibility", Domain.COMPETITION, "domain_handoff", "root leaf hands off divisor"),
    ("19.16", "nt_short_proof_assembly_19_16", "NtShortProofAssemblyGenerator", "Geometry to Algebra Assembly", Domain.COMPETITION, "domain_handoff", "metric predicate becomes equation"),
    ("19.17", "distractor_repair_19_17", "DistractorRepairGenerator", "Distractor Repair", Domain.COMPETITION, "theorem_recognition_mixed", "failed precondition repaired by lemma"),
    ("19.18", "long_numeric_trace_19_18", "LongNumericTraceGenerator", "Long High-SNR Numeric Trace", Domain.COMPETITION, "solution_assembly", "large arithmetic chunked by leaves"),
)

_STAGE28 = (
    ("28.1", "algebra_proof_assembly_28_1", "AlgebraProofAssemblyGenerator", "Algebra Proof Assembly", Domain.ALGEBRA, "proof_assembly", "algebra leaves plus dependency graph"),
    ("28.2", "inequality_proof_assembly_28_2", "InequalityProofAssemblyGenerator", "Inequality Proof Assembly", Domain.ALGEBRA, "proof_assembly", "domain ledger and equality"),
    ("28.3", "fe_proof_assembly_28_3", "FeProofAssemblyGenerator", "Functional Equation Proof Assembly", Domain.ALGEBRA, "proof_assembly", "substitution dependency graph"),
    ("28.4", "nt_proof_assembly_28_4", "NtProofAssemblyGenerator", "Number Theory Proof Assembly", Domain.NUMBER_THEORY, "proof_assembly", "theorem preconditions and residues"),
    ("28.5", "geometry_proof_assembly_28_5", "GeometryProofAssemblyGenerator", "Geometry Proof Assembly", Domain.GEOMETRY, "proof_assembly", "predicate construction then theorem"),
    ("28.6", "combinatorics_proof_assembly_28_6", "CombinatoricsProofAssemblyGenerator", "Combinatorics Proof Assembly", Domain.COMBINATORICS, "proof_assembly", "counting leaves and construction"),
    ("28.7", "two_domain_proof_assembly_28_7", "TwoDomainProofAssemblyGenerator", "Two-Domain Proof Assembly", Domain.COMPETITION, "proof_assembly", "domain handoff interface"),
    ("28.8", "three_domain_proof_assembly_28_8", "ThreeDomainProofAssemblyGenerator", "Three-Domain Proof Assembly", Domain.COMPETITION, "proof_assembly", "three leaves joined"),
    ("28.9", "case_split_heavy_proof_28_9", "CaseSplitHeavyProofGenerator", "Case Split Heavy Proof", Domain.COMPETITION, "proof_assembly", "case coverage"),
    ("28.10", "contradiction_heavy_proof_28_10", "ContradictionHeavyProofGenerator", "Contradiction Heavy Proof", Domain.COMPETITION, "proof_assembly", "assumption to contradiction"),
    ("28.11", "construction_heavy_proof_28_11", "ConstructionHeavyProofGenerator", "Construction Heavy Proof", Domain.COMPETITION, "proof_assembly", "witness construction"),
    ("28.12", "theorem_distractor_rejection_proof_28_12", "TheoremDistractorRejectionProofGenerator", "Theorem-Distractor Rejection Proof", Domain.COMPETITION, "proof_assembly", "bad theorem rejected"),
    ("28.13", "proof_repair_missing_lemma_28_13", "ProofRepairMissingLemmaGenerator", "Proof Repair / Missing Lemma", Domain.COMPETITION, "proof_assembly", "missing lemma inserted"),
    ("28.14", "formalization_ready_proof_state_28_14", "FormalizationReadyProofStateGenerator", "Formalization-Ready Proof State", Domain.COMPETITION, "proof_assembly", "typed proof state"),
    ("28.15", "imo_lite_full_trace_28_15", "ImoLiteFullTraceGenerator", "IMO-Lite Full Trace", Domain.COMPETITION, "proof_assembly", "full multi-lemma trace"),
)

for row in _STAGE17:
    _register(_Spec(*row, problem_types=("core", "edge", "domain", "distractor", "repair", "handoff"), builder=_recognition_builder))

for row in _STAGE18:
    problem_types = (
        ("core", "edge", "domain", "dependency", "witness", "repair")
        if row[0] in {"18.9", "18.15"}
        else ("core", "edge")
    )
    _register(_Spec(*row, problem_types=problem_types, builder=_formalization_builder))

for row in _STAGE19:
    problem_types = (
        ("core", "edge", "domain", "dependency", "witness", "repair")
        if row[0] == "19.17"
        else ("core", "edge")
    )
    _register(_Spec(*row, problem_types=problem_types, builder=_assembly_builder))

for row in _STAGE28:
    problem_types = (
        ("core", "edge")
        if row[0] == "28.14"
        else ("core", "edge", "case", "contradiction", "repair", "formal")
    )
    _register(_Spec(*row, problem_types=problem_types, builder=_assembly_builder))
