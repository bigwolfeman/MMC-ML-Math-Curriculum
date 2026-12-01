"""Stage 17 strategy-selection generators — route-then-execute rewrite.

2026-07-19 trace-grammar rewrite (band_B family_17). The pre-rewrite generators
leaked the classification labels into the ``given:`` line (``true={...}`` *was*
the answer), answered a constant strategy string, and printed a decorative,
never-used ``n``. Recognition was never consequential: choosing the wrong route
still produced a "correct" liturgy.

This rewrite teaches selection by executing the chosen opening to a **computed
answer** (family_17 §3): the ``route:`` atom carries the selection (closed
enum), and the answer is the numeric outcome of carrying that route out — so a
wrong route cannot reach the right answer. The shared arithmetic lives in
:mod:`olympiad_data.generators.strategy_routes`; the certification oracle
(`certification/oracles/mixed.py`) recomputes it from ``Problem.cert_payload``
and refuses to certify a tampered answer.
"""

from __future__ import annotations

import math
import random
from typing import Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.cert_payload import encode_cert_payload
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.strategy_routes import LANE_ROUTES, recompute
from olympiad_data.generators.trace_dsl import Trace

__all__ = [
    "AlgebraVsInequalityGenerator",
    "GeometryVsAlgebraizationGenerator",
    "CountingVsRecurrenceGenerator",
    "NumberTheoryVsBoundingGenerator",
    "InvariantRecognitionGenerator",
    "SubstitutionRecognitionGenerator",
    "TheoremRecognitionMixedGenerator",
]

_CERT_FAMILY = "stage17_route"


def _fmt(value: int) -> str:
    return f"{value:,}"


def _signed(coef: int, var: str) -> str:
    """Signed term with a leading operator, e.g. ``+ 6x`` / ``− 6x`` / ``+ 13``.

    Uses the proper Unicode minus for the scratchpad; ``var`` is "" for a
    constant term.
    """
    op = "+" if coef >= 0 else "−"
    body = f"{_fmt(abs(coef))}{var}" if (abs(coef) != 1 or var == "") else var
    return f"{op} {body}"


def _quad(b: int, c: int) -> str:
    """Render ``x^2 + b x + c`` with proper signs (b, c may be negative/zero)."""
    parts = ["x^2"]
    if b != 0:
        parts.append(_signed(b, "x"))
    if c != 0:
        parts.append(_signed(c, ""))
    return " ".join(parts)


def _vertex(h: int, m: int) -> str:
    """Render ``(x + h)^2 + m`` with proper signs."""
    inner = "x" if h == 0 else f"x {'+' if h >= 0 else '−'} {_fmt(abs(h))}"
    tail = "" if m == 0 else f" {'+' if m >= 0 else '−'} {_fmt(abs(m))}"
    return f"({inner})^2{tail}"


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


class _Stage17Base(ProblemGenerator):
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

    def _emit(
        self,
        *,
        question: str,
        trace: Trace,
        answer: str,
        route: str,
        distractor: str,
        inputs: dict,
        problem_type: str,
        numeric_answer: float | None,
    ) -> Problem:
        payload = encode_cert_payload(
            {
                "family": _CERT_FAMILY,
                "stage": self.stage,
                "route": route,
                "distractor": distractor,
                "inputs": inputs,
            }
        )
        return Problem(
            question_template=question,
            steps=trace.build(),
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=1.0,
            numeric_answer=numeric_answer,
            symbolic_answer=answer,
            cert_payload=payload,
        )

    def _distractor(self, rng: random.Random, route: str) -> str:
        """Every competing route of the lane, in LANE_ROUTES order, comma-joined.

        The gate rejects all other legal openings, so the rejected set is a function of the
        route the question fixes. It used to be ONE random pick among them, which in the
        three-route lanes (17.4, 17.7) put a name in the trace that no question decides
        (Q-DSL W3). The pick still advances ``rng`` so every other draw of band 17 stays as
        it was.
        """
        alternatives = [r for r in LANE_ROUTES[self.stage] if r != route]
        if not alternatives:
            return route
        rng.choice(alternatives)
        return ",".join(alternatives)


# ---------------------------------------------------------------------------
# 17.1 — exact solve vs completing-square bound
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("algebra_vs_inequality_17_1")
class AlgebraVsInequalityGenerator(_Stage17Base):
    _stage = "17.1"
    _domain = Domain.ALGEBRA
    _problem_types = ["exact_solve", "bound"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        route = problem_type if problem_type in self._problem_types else rng.choice(self._problem_types)
        distractor = self._distractor(rng, route)
        if route == "exact_solve":
            root = rng.choice((-100, -10, -1, 0, 1, 9, 10, 99, 100, 1_000))
            inputs = {"root": root}
            answer, numeric = recompute(route, inputs)
            binom = "x" if root == 0 else f"x {'−' if root >= 0 else '+'} {_fmt(abs(root))}"
            question = _question(
                rng,
                (
                    "Decide the opening — exact solve or completing-square bound — for $({binom})^2=0$, and carry it out: give $x$.",
                    "For $({binom})^2=0$, choose exact solve or bounding and report $x$.",
                    "Open $({binom})^2=0$ with the right route and give the solution $x$.",
                    "Solve or bound? Carry out the legal opening for $({binom})^2=0$ and give $x$.",
                    "Pick the opening move for $({binom})^2=0$ and compute $x$.",
                ),
                binom=binom,
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"({binom})^2=0")
                .goal("x")
                .route(route)
                .gate(f"goal=x ✗ {distractor}")
                .rw(f"({binom})^2=0 → {binom}=0")
                .rw(f"{binom}=0 → x={_fmt(root)}")
                .check(f"({_fmt(root)} {'−' if root >= 0 else '+'} {_fmt(abs(root))})^2=0" if root else "(0)^2=0")
                .answer(answer)
            )
        else:  # bound
            h = rng.choice((-100, -50, -5, -1, 1, 3, 5, 50, 100))
            b = 2 * h
            m = rng.choice((0, 1, 2, 4, 6, 13, 31, 100, 999))
            c = m + h * h
            inputs = {"b": b, "c": c}
            answer, numeric = recompute(route, inputs)
            quad = _quad(b, c)
            question = _question(
                rng,
                (
                    "Decide the opening — exact solve or completing-square bound — for $q(x)={quad}$ over all reals, and carry it out: give $\\min q$.",
                    "For $q(x)={quad}$, choose exact solve or bounding and report $\\min q$.",
                    "Open $q(x)={quad}$ with the right route and give $\\min q$ over the reals.",
                    "Solve or bound? Carry out the legal opening for $q(x)={quad}$ and give $\\min q$.",
                    "Pick the opening move for $q(x)={quad}$ and compute $\\min q$.",
                ),
                quad=quad,
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"q(x)={quad}")
                .goal("min q")
                .route(route)
                .gate(f"goal=min ✗ {distractor}")
                .rw(f"{quad} = {_vertex(h, m)}")
                .gate(f"{_vertex(h, 0)} ≥ 0")
                .eval(f"min q = {_fmt(m)}")
                .check(f"{_fmt(m)} + {_fmt(h * h)} = {_fmt(c)}")
                .answer(answer)
            )
        return self._emit(
            question=question, trace=trace, answer=answer, route=route,
            distractor=distractor, inputs=inputs, problem_type=route, numeric_answer=numeric,
        )


# ---------------------------------------------------------------------------
# 17.2 — coordinate intersection vs synthetic cyclic angle
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("geometry_vs_algebraization_17_2")
class GeometryVsAlgebraizationGenerator(_Stage17Base):
    _stage = "17.2"
    _domain = Domain.GEOMETRY
    _problem_types = ["coordinate_intersection", "synthetic_cyclic"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        route = problem_type if problem_type in self._problem_types else rng.choice(self._problem_types)
        distractor = self._distractor(rng, route)
        if route == "coordinate_intersection":
            r = rng.choice((3, 4, 5, 10, 13, 25, 100, 1_000))
            # spread c over {below, equal, above} r so the 0/1/2 answer varies
            c = rng.choice((0, 1, 2, r - 1, r, r + 1, r + 5))
            inputs = {"r": r, "c": c}
            answer, numeric = recompute(route, inputs)
            question = _question(
                rng,
                (
                    "Circle $x^2+y^2={r2}$, line $y={c}$. Choose the synthetic or coordinate opening and carry it out: how many intersection points?",
                    "How many points meet circle $x^2+y^2={r2}$ and line $y={c}$? Pick the opening and execute it.",
                    "Line $y={c}$ and circle $x^2+y^2={r2}$: choose coordinate or synthetic and count intersections.",
                    "For circle $x^2+y^2={r2}$ and $y={c}$, open with the right route and give the intersection count.",
                    "Count intersections of $x^2+y^2={r2}$ with $y={c}$ after picking the opening.",
                ),
                r2=_fmt(r * r),
                c=_fmt(c),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"x^2+y^2={_fmt(r * r)}, y={_fmt(c)}")
                .goal("#(line ∩ circle)")
                .route(route)
                .gate(f"data=coordinates ✗ {distractor}")
                .rw(f"y={_fmt(c)} → x^2={_fmt(r * r)}−{_fmt(c * c)}={_fmt(r * r - c * c)}")
                .gate(f"{_fmt(r * r - c * c)} {'>' if r * r - c * c > 0 else ('=' if r * r == c * c else '<')} 0")
                .eval(f"#solutions = {answer}")
                .check(f"{_fmt(c * c)}+{_fmt(r * r - c * c)}={_fmt(r * r)}")
                .answer(answer)
            )
        else:  # synthetic_cyclic
            angle = rng.choice((10, 20, 30, 36, 45, 54, 60, 72, 78, 90, 100, 108, 120, 135, 144, 150, 160))
            inputs = {"angle": angle}
            answer, numeric = recompute(route, inputs)
            question = _question(
                rng,
                (
                    "Cyclic quadrilateral $ABCD$ with $\\angle A={angle}°$. Choose the synthetic or coordinate opening and carry it out: find $\\angle C$.",
                    "In cyclic $ABCD$, $\\angle A={angle}°$. Pick the opening and compute $\\angle C$.",
                    "$ABCD$ is cyclic, $\\angle A={angle}°$. Open synthetically or by coordinates and give $\\angle C$.",
                    "For cyclic $ABCD$ with $\\angle A={angle}°$, choose the route and find the opposite angle $\\angle C$.",
                    "Cyclic $ABCD$, $\\angle A={angle}°$: carry out the legal opening and report $\\angle C$.",
                ),
                angle=_fmt(angle),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"cyclic(ABCD), ∠A={_fmt(angle)}")
                .goal("∠C")
                .route(route)
                .gate(f"data=incidence ✗ {distractor}")
                .use("cyclic_opposite", "∠A+∠C=180")
                .eval(f"∠C=180−{_fmt(angle)}={answer}")
                .check(f"{_fmt(angle)}+{answer}=180")
                .answer(answer)
            )
        return self._emit(
            question=question, trace=trace, answer=answer, route=route,
            distractor=distractor, inputs=inputs, problem_type=route, numeric_answer=numeric,
        )


# ---------------------------------------------------------------------------
# 17.3 — direct count vs recurrence
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("counting_vs_recurrence_17_3")
class CountingVsRecurrenceGenerator(_Stage17Base):
    _stage = "17.3"
    _domain = Domain.COMBINATORICS
    _problem_types = ["direct_count_subsets", "recurrence_tiling"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        route = problem_type if problem_type in self._problem_types else rng.choice(self._problem_types)
        distractor = self._distractor(rng, route)
        if route == "direct_count_subsets":
            # cap so 2^n fits the ~4-digit answer budget and stays readable
            n = rng.choice((2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13))
            inputs = {"n": n}
            answer, numeric = recompute(route, inputs)
            question = _question(
                rng,
                (
                    "How many subsets does a {n}-element set have? Choose direct counting or a recurrence and carry it out.",
                    "Count the subsets of a {n}-element set — pick direct counting or a recurrence and execute it.",
                    "A set has {n} elements. Choose the opening and report its number of subsets.",
                    "Open with the right route and give the subset count of a {n}-element set.",
                    "Direct count or recurrence? Carry it out and give #subsets of a {n}-element set.",
                ),
                n=_fmt(n),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"|S|={_fmt(n)}")
                .goal("#subsets")
                .route(route)
                .gate(f"choices=independent ✗ {distractor}")
                .use("product_rule", f"#=2^{_fmt(n)}")
                .eval(f"2^{_fmt(n)}={answer}")
                .check(f"2·2^{_fmt(n - 1)}={answer}")
                .answer(answer)
            )
        else:  # recurrence_tiling
            n = rng.choice((3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16))
            inputs = {"n": n}
            answer, numeric = recompute(route, inputs)
            a, b = 1, 2
            chain = [1, 2]
            for _ in range(n - 2):
                a, b = b, a + b
                chain.append(b)
            question = _question(
                rng,
                (
                    "Tilings of a length-{n} board by monomers and dominoes: choose direct counting or a recurrence and carry it out.",
                    "Count tilings of a $1×{n}$ board with monomers and dominoes — pick the opening and execute it.",
                    "A $1×{n}$ board is tiled by tiles of size 1 and 2. Choose the route and give the count.",
                    "Open with the right route and report the number of monomer/domino tilings of a length-{n} board.",
                    "Direct count or recurrence? Carry it out for a length-{n} monomer/domino board.",
                ),
                n=_fmt(n),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"board 1×{_fmt(n)}, tiles {{1,2}}")
                .goal(f"T({_fmt(n)})")
                .route(route)
                .gate(f"state=prefix ✗ {distractor}")
                .rw("T(k)=T(k−1)+T(k−2); T(1)=1, T(2)=2")
                .eval(f"T(3)=2+1=3" if n >= 3 else "T(2)=2")
                .eval(f"T({_fmt(n)})={_fmt(chain[-2])}+{_fmt(chain[-3])}={answer}" if n >= 3 else f"T(2)={answer}")
                .check(f"{_fmt(chain[-2])}+{_fmt(chain[-3])}={answer}" if n >= 3 else f"2={answer}")
                .answer(answer)
            )
        return self._emit(
            question=question, trace=trace, answer=answer, route=route,
            distractor=distractor, inputs=inputs, problem_type=route, numeric_answer=numeric,
        )


# ---------------------------------------------------------------------------
# 17.4 — modular obstruction vs CRT vs finite bound
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("number_theory_vs_bounding_17_4")
class NumberTheoryVsBoundingGenerator(_Stage17Base):
    _stage = "17.4"
    _domain = Domain.NUMBER_THEORY
    _problem_types = ["crt", "finite_bound_divisors", "modular_table"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        route = problem_type if problem_type in self._problem_types else rng.choice(self._problem_types)
        distractor = self._distractor(rng, route)
        if route == "crt":
            m1, m2 = rng.choice(((5, 7), (7, 9), (5, 9), (7, 11), (8, 9), (9, 11), (11, 13)))
            a = rng.randrange(m1)
            b = rng.randrange(m2)
            inputs = {"a": a, "m1": m1, "b": b, "m2": m2}
            answer, numeric = recompute(route, inputs)
            inv = pow(m1, -1, m2)
            t = ((b - a) * inv) % m2
            question = _question(
                rng,
                (
                    "Find the least $x\\ge 0$ with $x\\equiv {a}\\pmod {m1}$ and $x\\equiv {b}\\pmod {m2}$. Pick the number-theoretic opening and carry it out.",
                    "Least nonnegative $x$ with $x\\equiv {a}\\ (\\bmod\\ {m1})$, $x\\equiv {b}\\ (\\bmod\\ {m2})$? Choose the opening and execute it.",
                    "Solve $x\\equiv {a}\\pmod {m1}$, $x\\equiv {b}\\pmod {m2}$ for the smallest $x\\ge 0$ — pick the route.",
                    "Open with the right number-theory route and give the least $x\\ge 0$ solving $x\\equiv {a}\\pmod {m1}$, $x\\equiv {b}\\pmod {m2}$.",
                    "Which opening fits $x\\equiv {a}\\pmod {m1}$, $x\\equiv {b}\\pmod {m2}$? Carry it out for the least $x\\ge 0$.",
                ),
                a=_fmt(a), b=_fmt(b), m1=_fmt(m1), m2=_fmt(m2),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"x≡{_fmt(a)} mod {_fmt(m1)}, x≡{_fmt(b)} mod {_fmt(m2)}")
                .goal("min x≥0")
                .route(route)
                .gate(f"\\gcd({_fmt(m1)},{_fmt(m2)})=1 ✗ {distractor}")
                .sub(f"x={_fmt(a)}+{_fmt(m1)}t → {_fmt(a)}+{_fmt(m1)}t≡{_fmt(b)} mod {_fmt(m2)}")
                .rw(f"{_fmt(m1)}t≡{_fmt((b - a) % m2)} mod {_fmt(m2)}")
                .inv(f"t≡{_fmt(t)} mod {_fmt(m2)}")
                .eval(f"x={_fmt(a)}+{_fmt(m1)}·{_fmt(t)}={answer}")
                .check(f"{answer} mod {_fmt(m1)}={_fmt(a)}; {answer} mod {_fmt(m2)}={_fmt(b)}")
                .answer(answer)
            )
        elif route == "finite_bound_divisors":
            n = rng.choice((6, 12, 16, 24, 30, 36, 48, 60, 100, 144))
            inputs = {"N": n}
            answer, numeric = recompute(route, inputs)
            root = math.isqrt(n)
            question = _question(
                rng,
                (
                    "How many pairs of positive integers $x\\le y$ have $xy={n}$? Pick the opening and carry it out.",
                    "Count positive pairs $x\\le y$ with $xy={n}$ — choose the opening and execute it.",
                    "For $xy={n}$ with $0<x\\le y$, open with the right route and give the number of pairs.",
                    "Which opening fits $xy={n}$, $x\\le y$? Carry it out and count the pairs.",
                    "Report the count of positive $x\\le y$ solving $xy={n}$ after picking the opening.",
                ),
                n=_fmt(n),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"xy={_fmt(n)}, 0<x≤y")
                .goal("#pairs")
                .route(route)
                .gate(f"x≤√{_fmt(n)}<{_fmt(root + 1)} ✗ {distractor}")
                .eval(f"x∈{{1,…,{_fmt(root)}}}: count x∣{_fmt(n)}")
                .eval(f"#pairs={answer}")
                .check(f"{answer}=#{{x≤{_fmt(root)}: x∣{_fmt(n)}}}")
                .answer(answer)
            )
        else:  # modular_table
            m = rng.choice((4, 8, 5, 7, 9, 3))
            t = rng.randrange(m)
            inputs = {"t": t, "m": m}
            answer, numeric = recompute(route, inputs)
            squares = ",".join(str((x * x) % m) for x in range(m))
            question = _question(
                rng,
                (
                    "How many $x$ in $\\{{0,…,{m1}\\}}$ satisfy $x^2\\equiv {t}\\pmod {m}$? Pick the opening and carry it out.",
                    "Count $x\\in\\{{0,…,{m1}\\}}$ with $x^2\\equiv {t}\\ (\\bmod\\ {m})$ — choose the opening and execute it.",
                    "For $x^2\\equiv {t}\\pmod {m}$ on $x\\in\\{{0,…,{m1}\\}}$, open with the right route and give the count.",
                    "Which opening fits $x^2\\equiv {t}\\pmod {m}$? Carry it out and count solutions in $\\{{0,…,{m1}\\}}$.",
                    "Report the number of $x\\in\\{{0,…,{m1}\\}}$ with $x^2\\equiv {t}\\pmod {m}$ after picking the opening.",
                ),
                m=_fmt(m), m1=_fmt(m - 1), t=_fmt(t),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"x^2≡{_fmt(t)} mod {_fmt(m)}, x∈{{0,…,{_fmt(m - 1)}}}")
                .goal("#solutions")
                .route(route)
                .gate(f"target=all_integers ✗ {distractor}")
                .eval(f"x^2 mod {_fmt(m)} → ({squares})")
                .eval(f"#{{x: x^2≡{_fmt(t)}}}={answer}")
                .check(f"count of {_fmt(t)} in ({squares}) = {answer}")
                .answer(answer)
            )
        return self._emit(
            question=question, trace=trace, answer=answer, route=route,
            distractor=distractor, inputs=inputs, problem_type=route, numeric_answer=numeric,
        )


# ---------------------------------------------------------------------------
# 17.5 — invariant recognition (residue / parity)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("invariant_recognition_17_5")
class InvariantRecognitionGenerator(_Stage17Base):
    _stage = "17.5"
    _domain = Domain.COMBINATORICS
    _problem_types = ["residue_mod3", "residue_mod5", "residue_mixed"]
    _MOD_BY_TYPE = {"residue_mod3": (3,), "residue_mod5": (5,), "residue_mixed": (4, 6, 7, 9)}
    _MOVES = {3: "+3 or −6", 4: "+4 or −8", 5: "+5 or −10", 6: "+6 or −12", 7: "+7 or −14", 9: "+9 or −18"}

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type if problem_type in self._problem_types else rng.choice(self._problem_types)
        route = "residue_invariant"
        distractor = "greedy_search"
        mod = rng.choice(self._MOD_BY_TYPE[selected])
        start = rng.choice((0, 1, 2, 7, 13, 20, 45, 100, 101, 999, 1_000))
        inputs = {"start": start, "mod": mod}
        answer, numeric = recompute(route, inputs)
        r = start % mod
        moves = self._MOVES[mod]
        question = _question(
            rng,
            (
                "A counter starts at {start}; each move may {moves}. Which residue modulo {mod} is invariant, and what is its value?",
                "From {start}, moves that {moves} preserve a residue mod {mod}. Give that invariant value.",
                "Counter at {start}, moves {moves}: identify the preserved residue modulo {mod}.",
                "Each move on a counter at {start} is {moves}. Report the invariant residue mod {mod}.",
                "What residue mod {mod} does a counter starting at {start} keep under moves {moves}?",
            ),
            start=_fmt(start), moves=moves, mod=_fmt(mod),
        )
        trace = (
            Trace(question, max_lines=10)
            .given(f"start={_fmt(start)}; moves {{{moves}}}")
            .goal(f"invariant residue mod {_fmt(mod)}")
            .route(route)
            .gate(f"moves≡0 mod {_fmt(mod)} ✗ {distractor}")
            .fact("F1", f"moves ≡ 0 mod {_fmt(mod)}", just="eval")
            .gate(f"Δ≡0 mod {_fmt(mod)}", cites=["F1"])
            .eval(f"{_fmt(start)} mod {_fmt(mod)}={_fmt(r)}")
            .check(f"{_fmt(start)}−{_fmt(r)}≡0 mod {_fmt(mod)}")
            .answer(answer)
        )
        return self._emit(
            question=question, trace=trace, answer=answer, route=route,
            distractor=distractor, inputs=inputs, problem_type=selected, numeric_answer=numeric,
        )


# ---------------------------------------------------------------------------
# 17.6 — substitution recognition (symmetric / inner)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("substitution_recognition_17_6")
class SubstitutionRecognitionGenerator(_Stage17Base):
    _stage = "17.6"
    _domain = Domain.ALGEBRA
    _problem_types = ["symmetric_substitution", "inner_substitution"]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        route = problem_type if problem_type in self._problem_types else rng.choice(self._problem_types)
        distractor = self._distractor(rng, route)
        if route == "symmetric_substitution":
            s = rng.choice((3, 4, 5, 6, 7, 10, 11, 20, 100))
            inputs = {"s": s}
            answer, numeric = recompute(route, inputs)
            question = _question(
                rng,
                (
                    "$x+1/x={s}$. Choose the substitution opening and carry it out: find $x^2+1/x^2$.",
                    "Given $x+1/x={s}$, pick the substitution route and compute $x^2+1/x^2$.",
                    "For $x+1/x={s}$, open with the right substitution and give $x^2+1/x^2$.",
                    "$x+1/x={s}$: carry out the symmetric substitution and report $x^2+1/x^2$.",
                    "Compute $x^2+1/x^2$ from $x+1/x={s}$ after choosing the substitution.",
                ),
                s=_fmt(s),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"x+1/x={_fmt(s)}")
                .goal("x^2+1/x^2")
                .route(route)
                .gate(f"pattern=symmetric ✗ {distractor}")
                .sub(f"s=x+1/x → s={_fmt(s)}")
                .rw("x^2+1/x^2 = s^2−2")
                .eval(f"{_fmt(s)}^2−2={_fmt(s * s)}−2={answer}")
                .check("(x+1/x)^2=x^2+2+1/x^2 ✓")
                .answer(answer)
            )
        else:  # inner_substitution
            shift = rng.choice((-100, -10, -4, -1, 1, 4, 10, 100))
            ru1, ru2 = sorted(rng.sample((2, 3, 4, 5, 6, 8, 10, 12), 2))
            psum = ru1 + ru2
            prod = ru1 * ru2
            inputs = {"shift": shift, "ru1": ru1, "ru2": ru2}
            answer, numeric = recompute(route, inputs)
            inner = "x" if shift == 0 else f"x {'+' if shift >= 0 else '−'} {_fmt(abs(shift))}"
            question = _question(
                rng,
                (
                    "$({inner})^2 − {psum}({inner}) + {prod}=0$. Choose the substitution opening and carry it out: give all $x$.",
                    "Solve $({inner})^2 − {psum}({inner}) + {prod}=0$ — pick the substitution route and list every $x$.",
                    "For $({inner})^2 − {psum}({inner}) + {prod}=0$, open with the inner substitution and give all $x$.",
                    "Carry out the substitution for $({inner})^2 − {psum}({inner}) + {prod}=0$ and report all $x$.",
                    "List the solutions $x$ of $({inner})^2 − {psum}({inner}) + {prod}=0$ after choosing the substitution.",
                ),
                inner=inner, psum=_fmt(psum), prod=_fmt(prod),
            )
            xs = ", ".join(_fmt(u - shift) for u in (ru1, ru2))
            u_check = ru1
            x_check = ru1 - shift
            trace = (
                Trace(question, max_lines=10)
                .given(f"({inner})^2−{_fmt(psum)}({inner})+{_fmt(prod)}=0")
                .goal("x")
                .route(route)
                .gate(f"block={inner} repeats ✗ {distractor}")
                .sub(f"u={inner} → u^2−{_fmt(psum)}u+{_fmt(prod)}=0")
                .rw(f"(u−{_fmt(ru1)})(u−{_fmt(ru2)})=0 → u∈{{{_fmt(ru1)},{_fmt(ru2)}}}")
                .inv(f"x=u−({_fmt(shift)}) → x∈{{{xs}}}")
                .check(f"u={_fmt(u_check)} → x={_fmt(x_check)}")
                .answer(answer)
            )
        return self._emit(
            question=question, trace=trace, answer=answer, route=route,
            distractor=distractor, inputs=inputs, problem_type=route, numeric_answer=numeric,
        )


# ---------------------------------------------------------------------------
# 17.7 — theorem recognition (Ptolemy / AM-GM / CRT)
# ---------------------------------------------------------------------------
@GeneratorRegistry.register("theorem_recognition_mixed_17_7")
class TheoremRecognitionMixedGenerator(_Stage17Base):
    _stage = "17.7"
    _domain = Domain.GEOMETRY
    _problem_types = ["ptolemy", "am_gm", "crt"]

    # Pythagorean legs/hypotenuse; a rectangle ABCD has AB=CD=w, BC=DA=h,
    # diagonals AC=BD=d, and Ptolemy AC·BD=AB·CD+BC·DA gives d^2=w^2+h^2 → BD=d.
    _PYTHAG = ((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (6, 8, 10), (9, 12, 15))
    _SCALES = (1, 2, 3, 5, 10, 25)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        route = problem_type if problem_type in self._problem_types else rng.choice(self._problem_types)
        distractor = self._distractor(rng, route)
        if route == "ptolemy":
            w, h, d = rng.choice(self._PYTHAG)
            k = rng.choice(self._SCALES)
            w, h, d = w * k, h * k, d * k
            ab = cd = w
            bc = da = h
            ac = d
            inputs = {"AB": ab, "CD": cd, "BC": bc, "DA": da, "AC": ac}
            answer, numeric = recompute(route, inputs)
            question = _question(
                rng,
                (
                    "Cyclic quadrilateral $ABCD$: $AB={ab}$, $CD={cd}$, $BC={bc}$, $DA={da}$, $AC={ac}$. Recognize the theorem and compute $BD$.",
                    "In cyclic $ABCD$ with $AB={ab}$, $CD={cd}$, $BC={bc}$, $DA={da}$, $AC={ac}$, name the theorem and find $BD$.",
                    "$ABCD$ cyclic, $AB={ab}$, $CD={cd}$, $BC={bc}$, $DA={da}$, $AC={ac}$: recognize the theorem and give $BD$.",
                    "Recognize the theorem for cyclic $ABCD$ ($AB={ab}$, $CD={cd}$, $BC={bc}$, $DA={da}$, $AC={ac}$) and compute $BD$.",
                    "For cyclic $ABCD$ with sides $AB={ab}$, $CD={cd}$, $BC={bc}$, $DA={da}$ and diagonal $AC={ac}$, find $BD$.",
                ),
                ab=_fmt(ab), cd=_fmt(cd), bc=_fmt(bc), da=_fmt(da), ac=_fmt(ac),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"cyclic(ABCD); AB={_fmt(ab)}, CD={_fmt(cd)}, BC={_fmt(bc)}, DA={_fmt(da)}, AC={_fmt(ac)}")
                .goal("BD")
                .route(route)
                .gate(f"config=cyclic_quad ✗ {distractor}")
                .use("ptolemy", "AC·BD=AB·CD+BC·DA")
                .eval(f"{_fmt(ab)}·{_fmt(cd)}+{_fmt(bc)}·{_fmt(da)}={_fmt(ab * cd + bc * da)}")
                .rw(f"{_fmt(ac)}·BD={_fmt(ab * cd + bc * da)} → BD={answer}")
                .check(f"{_fmt(ac)}·{answer}={_fmt(ab * cd + bc * da)}")
                .answer(answer)
            )
        elif route == "am_gm":
            root = rng.choice((1, 2, 3, 5, 6, 10, 12, 20, 50))
            k = root * root
            inputs = {"k": k}
            answer, numeric = recompute(route, inputs)
            question = _question(
                rng,
                (
                    "$x>0$. Recognize the theorem and compute $\\min\\,({k}/x+x)$.",
                    "For $x>0$, name the theorem and find $\\min\\,({k}/x+x)$.",
                    "Recognize the inequality and compute the minimum of ${k}/x+x$ for $x>0$.",
                    "$x>0$: which theorem bounds ${k}/x+x$? Give its minimum.",
                    "Find $\\min_{{x>0}}\\,({k}/x+x)$ after recognizing the theorem.",
                ),
                k=_fmt(k),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"x>0; f={_fmt(k)}/x+x")
                .goal(f"min {_fmt(k)}/x+x")
                .route(route)
                .gate(f"terms>0 ✗ {distractor}")
                .use("am_gm", f"{_fmt(k)}/x+x ≥ 2√{_fmt(k)}")
                .eval(f"2√{_fmt(k)}=2·{_fmt(root)}={answer}")
                .eq_iff(f"{_fmt(k)}/x=x ← x={_fmt(root)}")
                .check(f"{_fmt(k)}/{_fmt(root)}+{_fmt(root)}={answer}")
                .answer(answer)
            )
        else:  # crt
            m1, m2 = rng.choice(((5, 7), (7, 9), (8, 9), (9, 11), (11, 13)))
            a = rng.randrange(m1)
            b = rng.randrange(m2)
            inputs = {"a": a, "m1": m1, "b": b, "m2": m2}
            answer, numeric = recompute(route, inputs)
            inv = pow(m1, -1, m2)
            t = ((b - a) * inv) % m2
            question = _question(
                rng,
                (
                    "Recognize the theorem for coprime moduli: least $x\\ge 0$ with $x\\equiv {a}\\pmod {m1}$, $x\\equiv {b}\\pmod {m2}$.",
                    "Name the theorem and find the least $x\\ge 0$ with $x\\equiv {a}\\pmod {m1}$, $x\\equiv {b}\\pmod {m2}$.",
                    "Which theorem merges $x\\equiv {a}\\pmod {m1}$, $x\\equiv {b}\\pmod {m2}$? Give the least $x\\ge 0$.",
                    "Recognize the theorem and compute the least $x\\ge 0$ solving $x\\equiv {a}\\pmod {m1}$, $x\\equiv {b}\\pmod {m2}$.",
                    "For coprime moduli, find the least $x\\ge 0$ with $x\\equiv {a}\\pmod {m1}$, $x\\equiv {b}\\pmod {m2}$.",
                ),
                a=_fmt(a), b=_fmt(b), m1=_fmt(m1), m2=_fmt(m2),
            )
            trace = (
                Trace(question, max_lines=10)
                .given(f"x≡{_fmt(a)} mod {_fmt(m1)}, x≡{_fmt(b)} mod {_fmt(m2)}")
                .goal("min x≥0")
                .route(route)
                .gate(f"\\gcd({_fmt(m1)},{_fmt(m2)})=1 ✗ {distractor}")
                .sub(f"x={_fmt(a)}+{_fmt(m1)}t → {_fmt(a)}+{_fmt(m1)}t≡{_fmt(b)} mod {_fmt(m2)}")
                .rw(f"{_fmt(m1)}t≡{_fmt((b - a) % m2)} mod {_fmt(m2)}")
                .inv(f"t≡{_fmt(t)} mod {_fmt(m2)}")
                .eval(f"x={_fmt(a)}+{_fmt(m1)}·{_fmt(t)}={answer}")
                .check(f"{answer} mod {_fmt(m1)}={_fmt(a)}; {answer} mod {_fmt(m2)}={_fmt(b)}")
                .answer(answer)
            )
        return self._emit(
            question=question, trace=trace, answer=answer, route=route,
            distractor=distractor, inputs=inputs, problem_type=route, numeric_answer=numeric,
        )
