"""Olympiad-style number theory strategy generators for Stage 8.

These generators avoid basic arithmetic repetition.  Each trace exposes a
small reusable tactic: residue cases, modular contradiction, Euclidean gcd
structure, valuations, divisibility constraints, Diophantine families, or
Pythagorean parametrization.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Tuple

from olympiad_data.core.digit_format import format_answer
from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.generators.registry import GeneratorRegistry


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt(n: int) -> str:
    return format_answer(n)


def _join_set(values: List[int]) -> str:
    return r"\{" + ", ".join(_fmt(v) for v in sorted(set(values))) + r"\}"


def _question(rng: random.Random, templates: Tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


def _extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return abs(a), 1 if a >= 0 else -1, 0
    g, x1, y1 = _extended_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def _pick_edge(rng: random.Random, edges: List[int], low: int, high: int, p: float = 0.45) -> int:
    if rng.random() < p:
        return rng.choice(edges)
    return rng.randint(low, high)


class _Stage8NumberTheoryBase(ProblemGenerator):
    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY


@GeneratorRegistry.register("residue_class_cases_8_1")
class ResidueClassCasesGenerator(_Stage8NumberTheoryBase):
    @property
    def stage(self) -> str:
        return "8.1"

    @property
    def problem_types(self) -> List[str]:
        return ["square_residue_set", "boundary_residue", "converse_residue", "negative_residue"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "boundary_residue":
            m = _pick_edge(rng, [9, 10, 99, 100, 999, 1000], 7, 30, p=0.7)
            r = m - 1
            steps = self.generate_reasoning({"kind": problem_type, "m": m, "r": r})
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "If $n \\equiv {r} \\pmod{{{m}}}$, find $n^2+n \\pmod{{{m}}}$.",
                        "Reduce $n^2+n$ modulo {m} from the boundary class $n\\equiv {r}$.",
                        "Use $n\\equiv -1\\pmod{{{m}}}$ to compute $n^2+n$ mod {m}.",
                    ),
                    r=_fmt(r),
                    m=_fmt(m),
                ),
                steps=steps,
                answer="0",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                numeric_answer=0.0,
            )

        if problem_type == "negative_residue":
            m = rng.choice([5, 7, 8, 11, 13])
            raw = -rng.choice([1, 2, 3, m - 1])
            residue = raw % m
            value = (raw * raw) % m
            steps = self.generate_reasoning(
                {"kind": problem_type, "m": m, "raw": raw, "residue": residue, "value": value}
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "If $n \\equiv {raw} \\pmod{{{m}}}$, find $n^2 \\pmod{{{m}}}$.",
                        "Reduce $n^2$ modulo {m} from the negative residue $n\\equiv {raw}$.",
                        "Normalize the negative class {raw} mod {m}, then square it.",
                    ),
                    raw=_fmt(raw),
                    m=_fmt(m),
                ),
                steps=steps,
                answer=_fmt(value),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                numeric_answer=float(value),
            )

        m = rng.choice([4, 5, 7, 8, 9, 10, 12])
        residues = list(range(m))
        square_residues = sorted({(r * r) % m for r in residues})
        if problem_type == "converse_residue":
            witnesses_by_target = {
                target: [r for r in residues if (r * r) % m == target]
                for target in square_residues
            }
            if rng.random() < 0.5:
                target = rng.choice(square_residues)
                # The witness is the smallest x with x^2 = target: one target per question
                # (a random witness, 3 or 7 mod 8, was a hidden choice, Q-DSL W3). The
                # discarded pick keeps the draw stream, so the question wording is unchanged.
                rng.choice(witnesses_by_target[target])
                witness = min(witnesses_by_target[target])
                verdict = "yes"
            else:
                nonresidues = [r for r in residues if r not in square_residues]
                target = rng.choice(nonresidues)
                witness = None
                verdict = "no"
            steps = self.generate_reasoning(
                {
                    "kind": problem_type,
                    "m": m,
                    "target": target,
                    "square_residues": square_residues,
                    "witness": witness,
                    "verdict": verdict,
                }
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Decide whether {target} is a square residue modulo {m}.",
                        "Is there an integer $x$ with $x^2\\equiv {target}\\pmod{{{m}}}$?",
                        "Test the converse question: does residue {target} occur as $x^2$ mod {m}?",
                    ),
                    target=_fmt(target),
                    m=_fmt(m),
                ),
                steps=steps,
                answer=verdict,
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        steps = self.generate_reasoning(
            {
                "kind": problem_type,
                "m": m,
                "residues": residues,
                "square_residues": square_residues,
            }
        )
        return Problem(
            question_template=_question(
                rng,
                (
                    "Find the possible residues of $n^2 \\pmod{{{m}}}$.",
                    "List the square residues modulo {m}.",
                    "Compute the residue set attained by $n^2$ mod {m}.",
                ),
                m=_fmt(m),
            ),
            steps=steps,
            answer=_join_set(square_residues),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        kind = problem_data["kind"]
        m = problem_data["m"]
        if kind == "boundary_residue":
            r = problem_data["r"]
            return (
                _step(rf"{_fmt(r)} \equiv -1 \pmod{{{_fmt(m)}}}", "boundary_residue"),
                _step(rf"n \equiv -1 \pmod{{{_fmt(m)}}}", "substitute_residue"),
                _step(rf"n^2+n \equiv (-1)^2+(-1)", "evaluate"),
                _step(rf"n^2+n \equiv 0 \pmod{{{_fmt(m)}}}", "conclude"),
            )

        if kind == "negative_residue":
            raw = problem_data["raw"]
            residue = problem_data["residue"]
            value = problem_data["value"]
            return (
                _step(rf"{_fmt(raw)} \equiv {_fmt(residue)} \pmod{{{_fmt(m)}}}", "normalize_negative_residue"),
                _step(rf"n^2 \equiv ({_fmt(raw)})^2 \pmod{{{_fmt(m)}}}", "square_negative_class"),
                _step(rf"({_fmt(raw)})^2 \equiv {_fmt(value)} \pmod{{{_fmt(m)}}}", "reduce_square"),
                _step(rf"n^2 \equiv {_fmt(value)} \pmod{{{_fmt(m)}}}", "conclude"),
            )

        if kind == "converse_residue":
            target = problem_data["target"]
            square_residues = problem_data["square_residues"]
            witness = problem_data["witness"]
            if witness is not None:
                return (
                    _step(rf"{_fmt(witness)}^2 \equiv {_fmt(target)} \pmod{{{_fmt(m)}}}", "construct_witness"),
                    _step(rf"{_fmt(target)}\in {_join_set(square_residues)}", "confirm_residue"),
                    _step(rf"x\equiv {_fmt(witness)} \pmod{{{_fmt(m)}}}", "witness_class"),
                    _step(r"\text{answer}=\text{yes}", "conclude"),
                )
            return (
                _step(rf"x^2 \pmod{{{_fmt(m)}}}\in {_join_set(square_residues)}", "enumerate_residues"),
                _step(rf"{_fmt(target)}\notin {_join_set(square_residues)}", "reject_target"),
                _step(rf"x^2\equiv {_fmt(target)} \pmod{{{_fmt(m)}}}\Rightarrow\bot", "contradiction"),
                _step(r"\text{answer}=\text{no}", "conclude"),
            )

        residues = problem_data["residues"]
        square_residues = problem_data["square_residues"]
        row = ", ".join(rf"{r}^2\equiv{(r * r) % m}" for r in residues)
        return (
            _step(rf"n \equiv 0,1,\ldots,{m - 1} \pmod{{{m}}}", "case_split"),
            _step(rf"{row} \pmod{{{m}}}", "residue_table"),
            _step(rf"n^2 \pmod{{{m}}} \in {_join_set(square_residues)}", "collect"),
            _step(rf"\text{{possible residues}}={_join_set(square_residues)}", "conclude"),
        )


@GeneratorRegistry.register("modular_contradiction_8_2")
class ModularContradictionGenerator(_Stage8NumberTheoryBase):
    @property
    def stage(self) -> str:
        return "8.2"

    @property
    def problem_types(self) -> List[str]:
        return [
            "single_square_impossible",
            "sum_two_squares_impossible",
            "linear_congruence_impossible",
            "incompatible_crt_pair",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "sum_two_squares_impossible":
            q = _pick_edge(rng, [24, 25, 249, 250], 4, 80)
            rhs = 4 * q + 3
            steps = self.generate_reasoning({"kind": problem_type, "q": q, "rhs": rhs})
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Show that $x^2+y^2={rhs}$ has no integer solutions.",
                        "Reject integer solutions to $x^2+y^2={rhs}$ using residues.",
                        "Use a modulo 4 obstruction for $x^2+y^2={rhs}$.",
                    ),
                    rhs=_fmt(rhs),
                ),
                steps=steps,
                answer="no integer solutions",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "linear_congruence_impossible":
            a, rhs, m = rng.choice(
                [
                    (6, 5, 14),
                    (10, 6, 15),
                    (12, 10, 18),
                    (14, 9, 21),
                    (100, 11, 1000),
                ]
            )
            g = math.gcd(a, m)
            steps = self.generate_reasoning(
                {"kind": problem_type, "a": a, "rhs": rhs, "m": m, "g": g}
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Show that ${a}x\\equiv {rhs}\\pmod{{{m}}}$ has no solution.",
                        "Use the gcd obstruction to reject ${a}x\\equiv {rhs}$ mod {m}.",
                        "Decide solvability of the linear congruence ${a}x\\equiv {rhs}\\pmod{{{m}}}$.",
                    ),
                    a=_fmt(a),
                    rhs=_fmt(rhs),
                    m=_fmt(m),
                ),
                steps=steps,
                answer="no solution",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "incompatible_crt_pair":
            a, m, b, n = rng.choice(
                [
                    (1, 6, 2, 9),
                    (4, 10, 7, 15),
                    (8, 12, 3, 18),
                    (99, 100, 100, 1000),
                ]
            )
            g = math.gcd(m, n)
            gap = b - a
            steps = self.generate_reasoning(
                {"kind": problem_type, "a": a, "b": b, "m": m, "n": n, "g": g, "gap": gap}
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Show that $x\\equiv {a}\\pmod{{{m}}}$ and $x\\equiv {b}\\pmod{{{n}}}$ are incompatible.",
                        "Reject the CRT system $x\\equiv {a}$ mod {m}, $x\\equiv {b}$ mod {n}.",
                        "Use the shared gcd of {m} and {n} to test residues {a} and {b}.",
                    ),
                    a=_fmt(a),
                    b=_fmt(b),
                    m=_fmt(m),
                    n=_fmt(n),
                ),
                steps=steps,
                answer="no solution",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        m = rng.choice([4, 8, 9])
        square_residues = sorted({(r * r) % m for r in range(m)})
        impossible = [r for r in range(m) if r not in square_residues]
        target = rng.choice(impossible)
        steps = self.generate_reasoning(
            {"kind": problem_type, "m": m, "target": target, "square_residues": square_residues}
        )
        return Problem(
            question_template=_question(
                rng,
                (
                    "Show that $x^2 \\equiv {target} \\pmod{{{m}}}$ has no solution.",
                    "Reject the congruence $x^2\\equiv {target}$ mod {m}.",
                    "Use the square-residue table modulo {m} to test target {target}.",
                ),
                target=_fmt(target),
                m=_fmt(m),
            ),
            steps=steps,
            answer="no solution",
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        if problem_data["kind"] == "sum_two_squares_impossible":
            rhs = problem_data["rhs"]
            return (
                _step(r"x^2,y^2 \equiv 0 \text{ or } 1 \pmod{4}", "square_residues"),
                _step(r"x^2+y^2 \equiv 0,1,\text{ or }2 \pmod{4}", "sum_cases"),
                _step(rf"{_fmt(rhs)} \equiv 3 \pmod{{4}}", "rhs_residue"),
                _step(r"3 \notin \{0,1,2\}", "contradiction"),
            )

        if problem_data["kind"] == "linear_congruence_impossible":
            a = problem_data["a"]
            rhs = problem_data["rhs"]
            m = problem_data["m"]
            g = problem_data["g"]
            return (
                _step(rf"g=\gcd({_fmt(a)},{_fmt(m)})={_fmt(g)}", "precondition_gcd"),
                _step(rf"{_fmt(a)}x\equiv {_fmt(rhs)} \pmod{{{_fmt(m)}}}\Rightarrow {_fmt(g)}\mid {_fmt(rhs)}", "divisibility_gate"),
                _step(rf"{_fmt(g)}\nmid {_fmt(rhs)}", "reject_rhs"),
                _step(r"\text{no solution}", "conclude"),
            )

        if problem_data["kind"] == "incompatible_crt_pair":
            a = problem_data["a"]
            b = problem_data["b"]
            m = problem_data["m"]
            n = problem_data["n"]
            g = problem_data["g"]
            gap = problem_data["gap"]
            return (
                _step(rf"g=\gcd({_fmt(m)},{_fmt(n)})={_fmt(g)}", "shared_modulus_gcd"),
                _step(rf"x\equiv {_fmt(a)}, {_fmt(b)} \pmod{{{_fmt(g)}}}", "compatibility_requirement"),
                _step(rf"{_fmt(b)}-{_fmt(a)}={_fmt(gap)},\ {_fmt(g)}\nmid {_fmt(gap)}", "reject_residue_gap"),
                _step(r"\text{CRT system has no solution}", "conclude"),
            )

        m = problem_data["m"]
        target = problem_data["target"]
        square_residues = problem_data["square_residues"]
        return (
            _step(rf"x^2 \pmod{{{m}}} \in {_join_set(square_residues)}", "square_residues"),
            _step(rf"{target} \notin {_join_set(square_residues)}", "missing_residue"),
            _step(rf"x^2 \equiv {target} \pmod{{{m}}} \Rightarrow \bot", "contradiction"),
        )


@GeneratorRegistry.register("gcd_euclidean_structure_8_3")
class GcdEuclideanStructureGenerator(_Stage8NumberTheoryBase):
    @property
    def stage(self) -> str:
        return "8.3"

    @property
    def problem_types(self) -> List[str]:
        return ["consecutive_gcd", "controlled_gap_gcd", "target_gcd_check"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)

        if problem_type == "controlled_gap_gcd":
            gap = rng.choice([2, 3, 4, 6, 8, 10, 12])
            base = _pick_edge(rng, [96, 99, 996, 999], 4, 80)
            target_gcd = rng.choice([1, math.gcd(base, gap), gap])
            if target_gcd == gap:
                residue = (-base) % gap
            elif target_gcd == 1:
                residue = (1 - base) % gap
            else:
                residue = 0
            actual = math.gcd(base + residue, gap)
            steps = self.generate_reasoning(
                {"kind": problem_type, "base": base, "gap": gap, "residue": residue, "actual": actual}
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "If $n \\equiv {residue} \\pmod{{{gap}}}$, find $\\gcd(n+{base}, n+{base_gap})$.",
                        "Use a Euclidean difference to compute $\\gcd(n+{base},n+{base_gap})$ from $n\\equiv {residue}$ mod {gap}.",
                        "Find the fixed gcd of $n+{base}$ and $n+{base_gap}$ when $n \\equiv {residue} \\pmod{{{gap}}}$.",
                    ),
                    residue=_fmt(residue),
                    gap=_fmt(gap),
                    base=_fmt(base),
                    base_gap=_fmt(base + gap),
                ),
                steps=steps,
                answer=_fmt(actual),
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
                numeric_answer=float(actual),
            )

        if problem_type == "target_gcd_check":
            gap = rng.choice([4, 6, 8, 10, 12, 18])
            base = _pick_edge(rng, [96, 99, 996, 999], 4, 90)
            residue = rng.randrange(gap)
            actual = math.gcd(base + residue, gap)
            divisors = [d for d in range(1, gap + 1) if gap % d == 0 and d != actual]
            if rng.random() < 0.5 or not divisors:
                target = actual
                verdict = "yes"
            else:
                target = rng.choice(divisors)
                verdict = "no"
            steps = self.generate_reasoning(
                {
                    "kind": problem_type,
                    "base": base,
                    "gap": gap,
                    "residue": residue,
                    "actual": actual,
                    "target": target,
                    "verdict": verdict,
                }
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Can $\\gcd(n+{base},n+{base_gap})$ equal {target} when $n\\equiv {residue}\\pmod{{{gap}}}$?",
                        "Check the target gcd {target} for $n+{base}$ and $n+{base_gap}$ under $n\\equiv {residue}$ mod {gap}.",
                        "Accept or reject gcd {target} for $n+{base}$ and $n+{base_gap}$ when $n \\equiv {residue} \\pmod{{{gap}}}$.",
                    ),
                    base=_fmt(base),
                    base_gap=_fmt(base + gap),
                    target=_fmt(target),
                    residue=_fmt(residue),
                    gap=_fmt(gap),
                ),
                steps=steps,
                answer=verdict,
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        offset = _pick_edge(rng, [99, 999], 1, 40)
        steps = self.generate_reasoning({"kind": problem_type, "offset": offset})
        return Problem(
            question_template=_question(
                rng,
                (
                    "Find $\\gcd(n+{offset}, n+{next_offset})$ for integer $n$.",
                    "Compute the invariant gcd of consecutive shifts $n+{offset}$ and $n+{next_offset}$.",
                    "Use subtraction to simplify $\\gcd(n+{offset},n+{next_offset})$.",
                ),
                offset=_fmt(offset),
                next_offset=_fmt(offset + 1),
            ),
            steps=steps,
            answer="1",
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            numeric_answer=1.0,
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        if problem_data["kind"] == "controlled_gap_gcd":
            base = problem_data["base"]
            gap = problem_data["gap"]
            residue = problem_data["residue"]
            actual = problem_data["actual"]
            return (
                _step(rf"g=\gcd(n+{_fmt(base)},n+{_fmt(base + gap)})", "define"),
                _step(rf"g\mid (n+{_fmt(base + gap)})-(n+{_fmt(base)})={gap}", "euclid_difference"),
                _step(rf"n+{_fmt(base)} \equiv {residue + base} \pmod{{{gap}}}", "use_residue"),
                _step(rf"g=\gcd({_fmt(residue + base)},{gap})={_fmt(actual)}", "conclude"),
            )

        if problem_data["kind"] == "target_gcd_check":
            base = problem_data["base"]
            gap = problem_data["gap"]
            residue = problem_data["residue"]
            actual = problem_data["actual"]
            target = problem_data["target"]
            verdict = problem_data["verdict"]
            final_op = "accept_target_gcd" if verdict == "yes" else "reject_target_gcd"
            relation = "=" if verdict == "yes" else r"\ne"
            return (
                _step(rf"g=\gcd(n+{_fmt(base)},n+{_fmt(base + gap)})\mid {_fmt(gap)}", "difference_bounds_gcd"),
                _step(rf"n+{_fmt(base)}\equiv {_fmt(residue + base)} \pmod{{{_fmt(gap)}}}", "residue_projection"),
                _step(rf"g=\gcd({_fmt(residue + base)},{_fmt(gap)})={_fmt(actual)}", "compute_fixed_gcd"),
                _step(rf"{_fmt(actual)} {relation} {_fmt(target)}:\ \text{{answer}}={verdict}", final_op),
            )

        offset = problem_data["offset"]
        return (
            _step(rf"g=\gcd(n+{_fmt(offset)},n+{_fmt(offset + 1)})", "define"),
            _step(rf"g\mid (n+{_fmt(offset + 1)})-(n+{_fmt(offset)})=1", "euclid_difference"),
            _step(r"g\mid1", "divides_one"),
            _step(r"g=1", "conclude"),
        )


# The exponent draw of 8.4: N = (p^e1 u)^a (p^e2 v)^b, so v_p(N) = a e1 + b e2.
_VAL_E1 = (0, 1, 2, 3, 4, 5, 9, 10)
_VAL_E2 = (0, 1, 2, 3, 4, 6)
_VAL_A = (1, 2, 3)
_VAL_B = (1, 2, 4)
# A `yes` target t has v_p(N) in [t, t + 3]; a `no` target has v_p(N) in [t - 4, t - 1].
_THRESHOLD_REACH = 3


def _valuation_exponents_by_total() -> Dict[int, Tuple[Tuple[int, int, int, int], ...]]:
    """Every (e1, a, e2, b) of the 8.4 draw, keyed by a e1 + b e2. The draw picks
    each of the four uniformly and independently, so a uniform pick from one key
    is the draw conditioned on that valuation."""
    by_total: Dict[int, List[Tuple[int, int, int, int]]] = {}
    for e1 in _VAL_E1:
        for a in _VAL_A:
            for e2 in _VAL_E2:
                for b in _VAL_B:
                    by_total.setdefault(a * e1 + b * e2, []).append((e1, a, e2, b))
    return {total: tuple(group) for total, group in by_total.items()}


def _threshold_window(target: int, verdict: str) -> range:
    if verdict == "yes":
        return range(target, target + _THRESHOLD_REACH + 1)
    return range(max(0, target - _THRESHOLD_REACH - 1), target)


_VAL_BY_TOTAL = _valuation_exponents_by_total()
# Targets with a reachable valuation on both sides. A target outside this set
# could only take one verdict, so the target would give the verdict away.
_THRESHOLD_TARGETS = frozenset(
    t
    for t in range(1, max(_VAL_BY_TOTAL) + 2)
    if all(any(v in _VAL_BY_TOTAL for v in _threshold_window(t, verdict)) for verdict in ("yes", "no"))
)


@GeneratorRegistry.register("prime_valuation_8_4")
class PrimeValuationGenerator(_Stage8NumberTheoryBase):
    # The lane draw when no problem_type is given. One threshold lane in three
    # of four slots keeps the stage's 1:3 valuation:threshold mix and the RNG
    # stream of the draw, so a seed that drew `product_power_valuation` before
    # D-76 draws the same problem now.
    _LANE_DRAW = (
        "product_power_valuation",
        "divisibility_threshold",
        "divisibility_threshold",
        "divisibility_threshold",
    )

    @property
    def stage(self) -> str:
        return "8.4"

    @property
    def problem_types(self) -> List[str]:
        return ["product_power_valuation", "divisibility_threshold"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self._LANE_DRAW)
        if problem_type not in self.problem_types:
            raise ValueError(f"8.4 has no lane {problem_type!r}; lanes: {self.problem_types}")
        p = rng.choice([2, 3, 5, 7])
        e1 = rng.choice(_VAL_E1)
        e2 = rng.choice(_VAL_E2)
        a = rng.choice(_VAL_A)
        b = rng.choice(_VAL_B)
        u = rng.choice([q for q in [2, 3, 4, 5, 7, 8, 9, 10, 11] if q % p != 0])
        v = rng.choice([q for q in [2, 3, 4, 5, 7, 8, 9, 10, 11] if q % p != 0])
        n1 = (p**e1) * u
        n2 = (p**e2) * v
        total = a * e1 + b * e2

        if problem_type == "divisibility_threshold":
            # D-76: the verdict is a fair coin drawn after the target, and the
            # exponents are drawn again with v_p(N) inside the coin's window,
            # so P(yes | target) = 1/2 for every target and only comparing
            # v_p(N) with the target decides the answer. The target follows the
            # spread of the first draw: its valuation plus an offset in [-3, 4],
            # kept >= 1 (p^0 divides every N) and inside _THRESHOLD_TARGETS.
            offsets = [
                d
                for d in range(-_THRESHOLD_REACH, _THRESHOLD_REACH + 2)
                if total + d in _THRESHOLD_TARGETS
            ]
            target = total + rng.choice(offsets)
            side = rng.choice(("yes", "no"))
            e1, a, e2, b = rng.choice(
                [group for t in _threshold_window(target, side) for group in _VAL_BY_TOTAL.get(t, ())]
            )
            n1 = (p**e1) * u
            n2 = (p**e2) * v
            total = a * e1 + b * e2
            verdict = "yes" if total >= target else "no"
            steps = self.generate_reasoning(
                {
                    "kind": problem_type,
                    "p": p,
                    "e1": e1,
                    "e2": e2,
                    "a": a,
                    "b": b,
                    "n1": n1,
                    "n2": n2,
                    "total": total,
                    "target": target,
                    "verdict": verdict,
                }
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Decide whether ${p}^{{{target}}}$ divides ${n1}^{{{a}}}\\cdot{n2}^{{{b}}}$.",
                        "Use valuations to test ${p}^{{{target}}}\\mid {n1}^{{{a}}}\\cdot{n2}^{{{b}}}$.",
                        "Compare the {p}-adic exponent of ${n1}^{{{a}}}\\cdot{n2}^{{{b}}}$ with {target}.",
                    ),
                    p=_fmt(p),
                    target=_fmt(target),
                    n1=_fmt(n1),
                    n2=_fmt(n2),
                    a=_fmt(a),
                    b=_fmt(b),
                ),
                steps=steps,
                answer=verdict,
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        steps = self.generate_reasoning(
            {
                "kind": problem_type,
                "p": p,
                "e1": e1,
                "e2": e2,
                "a": a,
                "b": b,
                "n1": n1,
                "n2": n2,
                "total": total,
            }
        )
        return Problem(
            question_template=_question(
                rng,
                (
                    "Find $v_{p}({n1}^{{{a}}}\\cdot{n2}^{{{b}}})$ for $p={p}$.",
                    "Compute the {p}-adic valuation of ${n1}^{{{a}}}\\cdot{n2}^{{{b}}}$.",
                    "Add prime exponents to evaluate $v_{p}({n1}^{{{a}}}\\cdot{n2}^{{{b}}})$.",
                ),
                p=_fmt(p),
                n1=_fmt(n1),
                n2=_fmt(n2),
                a=_fmt(a),
                b=_fmt(b),
            ),
            steps=steps,
            answer=_fmt(total),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            numeric_answer=float(total),
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        p = problem_data["p"]
        e1 = problem_data["e1"]
        e2 = problem_data["e2"]
        a = problem_data["a"]
        b = problem_data["b"]
        n1 = problem_data["n1"]
        n2 = problem_data["n2"]
        total = problem_data["total"]
        base_steps = (
            _step(rf"v_{p}({_fmt(n1)})={e1},\ v_{p}({_fmt(n2)})={e2}", "factor_exponents"),
            _step(rf"v_{p}(A^rB^s)=r v_{p}(A)+s v_{p}(B)", "valuation_rule"),
            _step(rf"v_{p}= {a}({e1})+{b}({e2})={_fmt(total)}", "valuation_sum"),
        )
        if problem_data["kind"] == "divisibility_threshold":
            # p^t | N iff v_p(N) >= t: the compare line is one of two relations,
            # computed, and the line shape is the same on every draw.
            target = problem_data["target"]
            verdict = problem_data["verdict"]
            relation = r"\ge" if verdict == "yes" else r"<"
            return base_steps + (
                _step(rf"{_fmt(total)} {relation} {_fmt(target)}", "compare_threshold"),
                _step(rf"{p}^{_fmt(target)}\mid N:\ {verdict}", "conclude_threshold"),
            )
        return base_steps + (_step(rf"v_{p}(N)={_fmt(total)}", "conclude"),)


@GeneratorRegistry.register("divisibility_constraints_8_5")
class DivisibilityConstraintsGenerator(_Stage8NumberTheoryBase):
    @property
    def stage(self) -> str:
        return "8.5"

    @property
    def problem_types(self) -> List[str]:
        return [
            "linear_factor_constraint",
            "zero_boundary_constraint",
            "candidate_accept",
            "candidate_reject",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        m = _pick_edge(rng, [12, 24, 100, 1000], 6, 60, p=0.55)
        a = rng.randint(2, min(18, m - 1))
        r = 0 if problem_type == "zero_boundary_constraint" else rng.randint(0, m - 1)
        g = math.gcd(a, m)
        reduced_mod = m // g
        residues = sorted({(r + k * reduced_mod) % m for k in range(g)})
        if problem_type in {"candidate_accept", "candidate_reject"}:
            if problem_type == "candidate_accept":
                candidate = rng.choice(residues)
                verdict = "yes"
            else:
                blocked = [value for value in range(m) if value not in residues]
                candidate = rng.choice(blocked)
                verdict = "no"
            steps = self.generate_reasoning(
                {
                    "kind": problem_type,
                    "m": m,
                    "a": a,
                    "r": r,
                    "g": g,
                    "reduced_mod": reduced_mod,
                    "residues": residues,
                    "candidate": candidate,
                    "verdict": verdict,
                }
            )
            if problem_type == "candidate_accept":
                question_templates = (
                    "Verify that $n\\equiv {candidate}\\pmod{{{m}}}$ satisfies ${m}\\mid {a}(n-{r})$.",
                    "Confirm the allowed residue {candidate} for ${m}\\mid {a}(n-{r})$ modulo {m}.",
                    "Show that candidate class {candidate} passes the divisibility constraint ${m}\\mid {a}(n-{r})$.",
                )
            else:
                question_templates = (
                    "Show that $n\\equiv {candidate}\\pmod{{{m}}}$ fails ${m}\\mid {a}(n-{r})$.",
                    "Reject residue {candidate} for the divisibility constraint ${m}\\mid {a}(n-{r})$.",
                    "Prove candidate class {candidate} is not allowed by ${m}\\mid {a}(n-{r})$ modulo {m}.",
                )
            return Problem(
                question_template=_question(
                    rng,
                    question_templates,
                    candidate=_fmt(candidate),
                    m=_fmt(m),
                    a=_fmt(a),
                    r=_fmt(r),
                ),
                steps=steps,
                answer=verdict,
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )
        steps = self.generate_reasoning(
            {
                "kind": problem_type,
                "m": m,
                "a": a,
                "r": r,
                "g": g,
                "reduced_mod": reduced_mod,
                "residues": residues,
            }
        )
        if problem_type == "zero_boundary_constraint":
            question_templates = (
                "Find $n \\pmod{{{m}}}$ if ${m}\\mid {a}n$.",
                "Solve the zero-shift divisibility constraint ${m}\\mid {a}n$ modulo {m}.",
                "Lift the residue class forced by ${m}\\mid {a}n$.",
            )
        else:
            question_templates = (
                "Find $n \\pmod{{{m}}}$ if ${m}\\mid {a}(n-{r})$.",
                "Solve the divisibility constraint ${m}\\mid {a}(n-{r})$ modulo {m}.",
                "Lift the reduced residue class from ${m}\\mid {a}(n-{r})$.",
            )
        return Problem(
            question_template=_question(
                rng,
                question_templates,
                m=_fmt(m),
                a=_fmt(a),
                r=_fmt(r),
            ),
            steps=steps,
            answer=_join_set(residues),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        m = problem_data["m"]
        a = problem_data["a"]
        r = problem_data["r"]
        g = problem_data["g"]
        reduced_mod = problem_data["reduced_mod"]
        residues = problem_data["residues"]
        if problem_data["kind"] == "zero_boundary_constraint":
            return (
                _step(rf"g=\gcd({_fmt(a)},{_fmt(m)})={_fmt(g)}", "zero_gcd_constraint"),
                _step(rf"{_fmt(m)}\mid {_fmt(a)}n \Rightarrow {_fmt(reduced_mod)}\mid n", "divide_zero_boundary"),
                _step(rf"n\equiv 0 \pmod{{{_fmt(reduced_mod)}}}", "zero_residue_class"),
                _step(rf"n \pmod{{{_fmt(m)}}}\in {_join_set(residues)}", "lift_zero_residues"),
            )
        if problem_data["kind"] in {"candidate_accept", "candidate_reject"}:
            candidate = problem_data["candidate"]
            verdict = problem_data["verdict"]
            remainder = (candidate - r) % reduced_mod
            relation = "=" if verdict == "yes" else r"\ne"
            final_op = "accept_candidate" if verdict == "yes" else "reject_candidate"
            return (
                _step(rf"g=\gcd({_fmt(a)},{_fmt(m)})={_fmt(g)}", "candidate_gcd_constraint"),
                _step(rf"{_fmt(m)}\mid {_fmt(a)}(n-{_fmt(r)}) \Leftrightarrow n\equiv {_fmt(r)} \pmod{{{_fmt(reduced_mod)}}}", "candidate_reduced_gate"),
                _step(rf"{_fmt(candidate)}-{_fmt(r)}\equiv {_fmt(remainder)} {relation} 0 \pmod{{{_fmt(reduced_mod)}}}", "candidate_remainder"),
                _step(rf"\text{{answer}}={verdict}", final_op),
            )
        return (
            _step(rf"g=\gcd({_fmt(a)},{_fmt(m)})={_fmt(g)}", "gcd_constraint"),
            _step(rf"{_fmt(m)}\mid {_fmt(a)}(n-{_fmt(r)}) \Rightarrow {_fmt(reduced_mod)}\mid n-{_fmt(r)}", "divide_gcd"),
            _step(rf"n\equiv {_fmt(r)} \pmod{{{_fmt(reduced_mod)}}}", "reduced_constraint"),
            _step(rf"n \pmod{{{_fmt(m)}}}\in {_join_set(residues)}", "lift_residues"),
        )


@GeneratorRegistry.register("diophantine_family_8_6")
class DiophantineFamilyGenerator(_Stage8NumberTheoryBase):
    @property
    def stage(self) -> str:
        return "8.6"

    @property
    def problem_types(self) -> List[str]:
        return ["integer_family", "no_solution", "particular_solution", "zero_rhs_family"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "no_solution":
            a, b = rng.choice(
                [
                    (6, 4),
                    (8, 14),
                    (10, 20),
                    (12, 16),
                    (18, 27),
                    (99, 999),
                    (100, 1000),
                ]
            )
        else:
            a = rng.choice([6, 8, 10, 12, 15, 18, 21, 25, 99, 100])
            b = rng.choice([4, 9, 14, 16, 20, 27, 35, 45, 999, 1000])
        g, xg, yg = _extended_gcd(a, b)

        if problem_type == "no_solution":
            offset = 1 if g <= 2 else rng.randint(1, g - 1)
            c = g * rng.randint(2, 20) + offset
            steps = self.generate_reasoning({"kind": problem_type, "a": a, "b": b, "c": c, "g": g})
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Solve in integers: ${a}x+{b}y={c}$.",
                        "Decide integer solvability of ${a}x+{b}y={c}$.",
                        "Use the gcd condition for the linear Diophantine equation ${a}x+{b}y={c}$.",
                    ),
                    a=_fmt(a),
                    b=_fmt(b),
                    c=_fmt(c),
                ),
                steps=steps,
                answer="no integer solutions",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "zero_rhs_family":
            c = 0
            dx = b // g
            dy = a // g
            steps = self.generate_reasoning(
                {"kind": problem_type, "a": a, "b": b, "c": c, "g": g, "dx": dx, "dy": dy}
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Solve the homogeneous integer equation ${a}x+{b}y=0$.",
                        "Find all integer pairs with ${a}x+{b}y=0$.",
                        "Parametrize the zero-right-side Diophantine equation ${a}x+{b}y=0$.",
                    ),
                    a=_fmt(a),
                    b=_fmt(b),
                ),
                steps=steps,
                answer=f"x = {_fmt(dx)}t, y = -{_fmt(dy)}t",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        # Drop scale=0: at c=0 the general-solution / particular / zero_rhs branches all
        # reduce to the SAME homogeneous equation ax+by=0 but emit three different answer
        # surfaces ((0,0), x=0+dt/y=0-dt, x=dt/y=-dt). The dedicated zero_rhs_family branch
        # is the single canonical home for the homogeneous case.
        # particular_solution's check line (ax0+by0=c) restates the Bezout line
        # (ax_g+by_g=g) verbatim when scale == 1: at scale==1 c==g and (x0,y0)==
        # (xg,yg), so the two lines are byte-identical. Force a non-trivial scale
        # for that type so the check differs from Bezout. integer_family has no
        # such check line, so it keeps the full scale set including 1.
        if problem_type == "particular_solution":
            scale = rng.choice([2, 3, 5, 10])
        else:
            scale = rng.choice([1, 2, 3, 5, 10])
        c = g * scale
        x0 = xg * scale
        y0 = yg * scale
        dx = b // g
        dy = a // g
        if problem_type == "particular_solution":
            steps = self.generate_reasoning(
                {
                    "kind": problem_type,
                    "a": a,
                    "b": b,
                    "c": c,
                    "g": g,
                    "xg": xg,
                    "yg": yg,
                    "scale": scale,
                    "x0": x0,
                    "y0": y0,
                }
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Find one integer solution to ${a}x+{b}y={c}$.",
                        "Use Bezout coefficients to produce a particular solution of ${a}x+{b}y={c}$.",
                        "Give a single integer pair satisfying ${a}x+{b}y={c}$.",
                    ),
                    a=_fmt(a),
                    b=_fmt(b),
                    c=_fmt(c),
                ),
                steps=steps,
                answer=f"({_fmt(x0)}, {_fmt(y0)})",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )
        steps = self.generate_reasoning(
            {
                "kind": problem_type,
                "a": a,
                "b": b,
                "c": c,
                "g": g,
                "xg": xg,
                "yg": yg,
                "scale": scale,
                "x0": x0,
                "y0": y0,
                "dx": dx,
                "dy": dy,
            }
        )
        answer = f"x = {_fmt(x0)} + {_fmt(dx)}t, y = {_fmt(y0)} - {_fmt(dy)}t"
        return Problem(
            question_template=_question(
                rng,
                (
                    "Solve in integers: ${a}x+{b}y={c}$.",
                    "Find the integer family for ${a}x+{b}y={c}$.",
                    "Use Bezout data to parametrize ${a}x+{b}y={c}$.",
                ),
                a=_fmt(a),
                b=_fmt(b),
                c=_fmt(c),
            ),
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
        )

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        a = problem_data["a"]
        b = problem_data["b"]
        c = problem_data["c"]
        g = problem_data["g"]
        if problem_data["kind"] == "no_solution":
            return (
                _step(rf"g=\gcd({_fmt(a)},{_fmt(b)})={_fmt(g)}", "gcd_condition"),
                _step(rf"{_fmt(c)} \not\equiv 0 \pmod{{{_fmt(g)}}}", "not_divisible"),
                _step(rf"{_fmt(g)}\nmid {_fmt(c)} \Rightarrow \text{{no integer solutions}}", "conclude"),
            )

        if problem_data["kind"] == "zero_rhs_family":
            dx = problem_data["dx"]
            dy = problem_data["dy"]
            return (
                _step(rf"{_fmt(a)}x+{_fmt(b)}y=0 \Rightarrow {_fmt(a // g)}x=-{_fmt(b // g)}y", "divide_homogeneous_gcd"),
                _step(rf"\gcd({_fmt(a // g)},{_fmt(b // g)})=1", "coprime_reduced_coefficients"),
                _step(rf"x={_fmt(dx)}t,\ y=-{_fmt(dy)}t", "homogeneous_family"),
                _step(r"t\in\mathbb{Z}", "parameter_domain"),
            )

        xg = problem_data["xg"]
        yg = problem_data["yg"]
        scale = problem_data["scale"]
        x0 = problem_data["x0"]
        y0 = problem_data["y0"]
        if problem_data["kind"] == "particular_solution":
            return (
                _step(rf"\gcd({_fmt(a)},{_fmt(b)})={_fmt(g)},\ {_fmt(g)}\mid {_fmt(c)}", "gcd_condition"),
                _step(rf"{_fmt(a)}({_fmt(xg)})+{_fmt(b)}({_fmt(yg)})={_fmt(g)}", "bezout"),
                _step(rf"(x_0,y_0)={_fmt(scale)}({_fmt(xg)},{_fmt(yg)})=({_fmt(x0)},{_fmt(y0)})", "scale_particular"),
                _step(rf"{_fmt(a)}({_fmt(x0)})+{_fmt(b)}({_fmt(y0)})={_fmt(c)}", "check_particular"),
            )
        dx = problem_data["dx"]
        dy = problem_data["dy"]
        return (
            _step(rf"\gcd({_fmt(a)},{_fmt(b)})={_fmt(g)},\ {_fmt(g)}\mid {_fmt(c)}", "gcd_condition"),
            _step(rf"{_fmt(a)}({_fmt(xg)})+{_fmt(b)}({_fmt(yg)})={_fmt(g)}", "bezout"),
            _step(rf"(x_0,y_0)={_fmt(scale)}({_fmt(xg)},{_fmt(yg)})=({_fmt(x0)},{_fmt(y0)})", "scale_particular"),
            _step(rf"x={_fmt(x0)}+{_fmt(dx)}t,\ y={_fmt(y0)}-{_fmt(dy)}t", "family"),
            _step(r"t\in\mathbb{Z}", "parameter_domain"),
        )


@GeneratorRegistry.register("pythagorean_param_8_7")
class PythagoreanParamGenerator(_Stage8NumberTheoryBase):
    @property
    def stage(self) -> str:
        return "8.7"

    @property
    def problem_types(self) -> List[str]:
        return [
            "generate_primitive",
            "boundary_gap_generate",
            "recover_params",
            "recover_from_even_leg",
            "recover_n_from_leg_hyp",
            "validate_primitive",
            "reject_nonprimitive",
            "reject_non_coprime_params",
            "reject_same_parity_params",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        if problem_type == "boundary_gap_generate":
            n = rng.choice([1, 2, 9, 24, 99])
            m = n + 1
        else:
            m, n = self._pick_params(rng)
        odd_leg = m * m - n * n
        even_leg = 2 * m * n
        hyp = m * m + n * n
        a, b = sorted((odd_leg, even_leg))
        common_data = {
            "kind": problem_type,
            "m": m,
            "n": n,
            "odd_leg": odd_leg,
            "even_leg": even_leg,
            "a": a,
            "b": b,
            "hyp": hyp,
        }

        if problem_type == "reject_nonprimitive":
            factor = rng.choice([2, 3, 5])
            bad_a = factor * a
            bad_b = factor * b
            bad_hyp = factor * hyp
            steps = self.generate_reasoning(
                {
                    **common_data,
                    "factor": factor,
                    "a": bad_a,
                    "b": bad_b,
                    "hyp": bad_hyp,
                }
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Decide whether $({a},{b},{hyp})$ is a primitive Pythagorean triple.",
                        "Test primitivity for the Pythagorean triple $({a},{b},{hyp})$.",
                        "Validate or reject primitive status of $({a},{b},{hyp})$.",
                    ),
                    a=_fmt(bad_a),
                    b=_fmt(bad_b),
                    hyp=_fmt(bad_hyp),
                ),
                steps=steps,
                answer="not primitive",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "reject_non_coprime_params":
            bad_m, bad_n = rng.choice([(6, 3), (10, 4), (14, 8), (25, 10)])
            bad_odd = bad_m * bad_m - bad_n * bad_n
            bad_even = 2 * bad_m * bad_n
            bad_hyp = bad_m * bad_m + bad_n * bad_n
            bad_a, bad_b = sorted((bad_odd, bad_even))
            param_gcd = math.gcd(bad_m, bad_n)
            steps = self.generate_reasoning(
                {
                    "kind": problem_type,
                    "m": bad_m,
                    "n": bad_n,
                    "odd_leg": bad_odd,
                    "even_leg": bad_even,
                    "a": bad_a,
                    "b": bad_b,
                    "hyp": bad_hyp,
                    "param_gcd": param_gcd,
                }
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Do Euclid parameters $m={m}, n={n}$ produce a primitive triple?",
                        "Reject or validate primitivity from the non-coprime pair $({m},{n})$.",
                        "Test the coprimality condition before using $m={m}, n={n}$ for a primitive triple.",
                    ),
                    m=_fmt(bad_m),
                    n=_fmt(bad_n),
                ),
                steps=steps,
                answer="not primitive",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "reject_same_parity_params":
            bad_m, bad_n = rng.choice([(5, 3), (7, 5), (9, 1), (25, 23)])
            bad_odd = bad_m * bad_m - bad_n * bad_n
            bad_even = 2 * bad_m * bad_n
            bad_hyp = bad_m * bad_m + bad_n * bad_n
            bad_a, bad_b = sorted((bad_odd, bad_even))
            steps = self.generate_reasoning(
                {
                    "kind": problem_type,
                    "m": bad_m,
                    "n": bad_n,
                    "odd_leg": bad_odd,
                    "even_leg": bad_even,
                    "a": bad_a,
                    "b": bad_b,
                    "hyp": bad_hyp,
                }
            )
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Do same-parity parameters $m={m}, n={n}$ produce a primitive triple?",
                        "Reject or validate primitivity from the same-parity pair $({m},{n})$.",
                        "Test the parity condition before using $m={m}, n={n}$ for a primitive triple.",
                    ),
                    m=_fmt(bad_m),
                    n=_fmt(bad_n),
                ),
                steps=steps,
                answer="not primitive",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        steps = self.generate_reasoning(common_data)

        if problem_type == "validate_primitive":
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Decide whether $({a},{b},{hyp})$ is a primitive Pythagorean triple.",
                        "Validate primitivity of the triple $({a},{b},{hyp})$.",
                        "Check that $({a},{b},{hyp})$ is primitive and Pythagorean.",
                    ),
                    a=_fmt(a),
                    b=_fmt(b),
                    hyp=_fmt(hyp),
                ),
                steps=steps,
                answer="primitive triple",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "recover_from_even_leg":
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "For primitive triple $({a},{b},{hyp})$ with even leg {even_leg}, recover $(m,n)$.",
                        "Use the even leg {even_leg} and hypotenuse {hyp} to recover Euclid parameters.",
                        "Recover $(m,n)$ from $c\\pm b_e$ for the triple $({a},{b},{hyp})$.",
                    ),
                    a=_fmt(a),
                    b=_fmt(b),
                    hyp=_fmt(hyp),
                    even_leg=_fmt(even_leg),
                ),
                steps=steps,
                answer=f"m = {_fmt(m)}, n = {_fmt(n)}",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "recover_n_from_leg_hyp":
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "For a primitive triple with odd leg {odd_leg} and hypotenuse {hyp}, recover $n$.",
                        "Use $(c-a_o)/2$ to recover $n$ from $a_o={odd_leg}, c={hyp}$.",
                        "Find Euclid's smaller parameter from odd leg {odd_leg} and hypotenuse {hyp}.",
                    ),
                    odd_leg=_fmt(odd_leg),
                    hyp=_fmt(hyp),
                ),
                steps=steps,
                answer=f"n = {_fmt(n)}",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "recover_params":
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "For primitive triple $({a},{b},{hyp})$, recover $(m,n)$.",
                        "Recover Euclid parameters from the primitive triple $({a},{b},{hyp})$.",
                        "Use $c\\pm a_o$ to find $(m,n)$ for $({a},{b},{hyp})$.",
                    ),
                    a=_fmt(a),
                    b=_fmt(b),
                    hyp=_fmt(hyp),
                ),
                steps=steps,
                answer=f"m = {_fmt(m)}, n = {_fmt(n)}",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        if problem_type == "boundary_gap_generate":
            return Problem(
                question_template=_question(
                    rng,
                    (
                        "Generate the primitive triple for the boundary case $m-n=1$ with $n={n}$.",
                        "Apply Euclid's formula when consecutive parameters are $m={m}, n={n}$.",
                        "Find the primitive triple from the adjacent pair $({m},{n})$.",
                    ),
                    m=_fmt(m),
                    n=_fmt(n),
                ),
                steps=steps,
                answer=f"({_fmt(a)}, {_fmt(b)}, {_fmt(hyp)})",
                stage=self.stage,
                domain=self.domain,
                problem_type=problem_type,
                difficulty=difficulty,
            )

        return Problem(
            question_template=_question(
                rng,
                (
                    "Generate a primitive Pythagorean triple from $m={m}, n={n}$.",
                    "Apply Euclid's formula to $m={m}, n={n}$.",
                    "Find the primitive triple determined by the coprime opposite-parity pair $({m},{n})$.",
                ),
                m=_fmt(m),
                n=_fmt(n),
            ),
            steps=steps,
            answer=f"({_fmt(a)}, {_fmt(b)}, {_fmt(hyp)})",
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
        )

    def _pick_params(self, rng: random.Random) -> Tuple[int, int]:
        for _ in range(200):
            m = _pick_edge(rng, [10, 25, 100], 3, 35, p=0.35)
            n = rng.randint(1, m - 1)
            if math.gcd(m, n) == 1 and (m - n) % 2 == 1:
                return m, n
        return 5, 2

    def generate_reasoning(self, problem_data: Dict) -> Tuple[ReasoningStep, ...]:
        m = problem_data["m"]
        n = problem_data["n"]
        odd_leg = problem_data["odd_leg"]
        even_leg = problem_data["even_leg"]
        a = problem_data["a"]
        b = problem_data["b"]
        hyp = problem_data["hyp"]

        if problem_data["kind"] == "recover_params":
            return (
                _step(r"c+a_o=2m^2,\ c-a_o=2n^2", "recover_formula"),
                _step(rf"{_fmt(hyp)}+{_fmt(odd_leg)}={_fmt(2 * m * m)}=2({_fmt(m)})^2", "recover_m"),
                _step(rf"{_fmt(hyp)}-{_fmt(odd_leg)}={_fmt(2 * n * n)}=2({_fmt(n)})^2", "recover_n"),
                _step(rf"(m,n)=({_fmt(m)},{_fmt(n)})", "conclude"),
            )

        if problem_data["kind"] == "recover_from_even_leg":
            s = m + n
            t = m - n
            return (
                _step(rf"{_fmt(hyp)}+{_fmt(even_leg)}={_fmt(s * s)}=({_fmt(s)})^2", "recover_sum"),
                _step(rf"{_fmt(hyp)}-{_fmt(even_leg)}={_fmt(t * t)}=({_fmt(t)})^2", "recover_difference"),
                _step(rf"m=\frac{{{_fmt(s)}+{_fmt(t)}}}{{2}}={_fmt(m)},\ n=\frac{{{_fmt(s)}-{_fmt(t)}}}{{2}}={_fmt(n)}", "solve_parameters"),
                _step(rf"(m,n)=({_fmt(m)},{_fmt(n)})", "conclude"),
            )

        if problem_data["kind"] == "recover_n_from_leg_hyp":
            return (
                _step(r"a_o=m^2-n^2,\ c=m^2+n^2", "odd_leg_hyp_formula"),
                _step(rf"\frac{{{_fmt(hyp)}-{_fmt(odd_leg)}}}{{2}}={_fmt(n * n)}", "isolate_n_square"),
                _step(rf"n^2={_fmt(n * n)}\Rightarrow n={_fmt(n)}", "recover_n"),
                _step(rf"\text{{smaller parameter}}={_fmt(n)}", "conclude"),
            )

        if problem_data["kind"] == "validate_primitive":
            return (
                _step(rf"{_fmt(a)}^2+{_fmt(b)}^2={_fmt(hyp)}^2", "check_equation"),
                _step(rf"\gcd({_fmt(a)},{_fmt(b)},{_fmt(hyp)})=1", "primitive_gcd"),
                _step(r"\text{exactly one leg is even}", "parity_invariant"),
                _step(r"\text{primitive triple}", "conclude"),
            )

        if problem_data["kind"] == "reject_nonprimitive":
            factor = problem_data["factor"]
            return (
                _step(rf"{_fmt(a)}^2+{_fmt(b)}^2={_fmt(hyp)}^2", "check_scaled_equation"),
                _step(rf"\gcd({_fmt(a)},{_fmt(b)},{_fmt(hyp)})={_fmt(factor)}", "nonprimitive_gcd"),
                _step(rf"{_fmt(factor)}>1", "reject_primitive"),
                _step(r"\text{not primitive}", "conclude"),
            )

        if problem_data["kind"] == "reject_non_coprime_params":
            param_gcd = problem_data["param_gcd"]
            triple_gcd = math.gcd(math.gcd(a, b), hyp)
            return (
                _step(rf"\gcd({_fmt(m)},{_fmt(n)})={_fmt(param_gcd)}>1", "noncoprime_parameters"),
                _step(rf"a={_fmt(odd_leg)},\ b={_fmt(even_leg)},\ c={_fmt(hyp)}", "compute_nonprimitive_triple"),
                _step(rf"\gcd({_fmt(a)},{_fmt(b)},{_fmt(hyp)})={_fmt(triple_gcd)}", "shared_triple_gcd"),
                _step(r"\text{not primitive}", "conclude"),
            )

        if problem_data["kind"] == "reject_same_parity_params":
            triple_gcd = math.gcd(math.gcd(a, b), hyp)
            return (
                _step(rf"\gcd({_fmt(m)},{_fmt(n)})=1", "coprime_parameters"),
                _step(rf"{_fmt(m)}-{_fmt(n)}\equiv 0 \pmod{{2}}", "same_parity_reject"),
                _step(rf"\gcd({_fmt(a)},{_fmt(b)},{_fmt(hyp)})={_fmt(triple_gcd)}", "even_triple_gcd"),
                _step(r"\text{not primitive}", "conclude"),
            )

        if problem_data["kind"] == "boundary_gap_generate":
            return (
                _step(rf"{_fmt(m)}-{_fmt(n)}=1", "boundary_gap"),
                _step(rf"\gcd({_fmt(m)},{_fmt(n)})=1,\ {_fmt(m)}-{_fmt(n)}\text{{ odd}}", "primitive_conditions"),
                _step(r"a=m^2-n^2,\ b=2mn,\ c=m^2+n^2", "euclid_formula"),
                _step(rf"\text{{triple}}=({_fmt(a)},{_fmt(b)},{_fmt(hyp)})", "conclude"),
            )

        return (
            _step(rf"\gcd({_fmt(m)},{_fmt(n)})=1,\ {_fmt(m)}-{_fmt(n)}\text{{ odd}}", "primitive_conditions"),
            _step(r"a=m^2-n^2,\ b=2mn,\ c=m^2+n^2", "euclid_formula"),
            _step(rf"a={_fmt(odd_leg)},\ b={_fmt(even_leg)},\ c={_fmt(hyp)}", "compute"),
            _step(rf"\text{{triple}}=({_fmt(a)},{_fmt(b)},{_fmt(hyp)})", "conclude"),
        )
