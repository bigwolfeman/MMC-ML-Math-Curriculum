"""Band 32 beside siblings.

32.13 ``span_membership_verdict`` (beside 32.11 ``stage32_span_membership``).

Requirement: band-32 decision-lanes family file §8 B-11 option (a), and
M9-COST-V2 §5: the question fixes a unique answer by asking yes or no only.
32.11 answers ``yes,c=(s,u)``; when the columns are dependent every pair
(s, u) with s·c1 + u·c2 = target is a correct certificate, so the target is not
unique and admission drops those draws, which makes a tool phrase predict
"no" on dependent columns (M9-COST-V2: DSL ``yes`` 35%, Python ``yes`` 1.9%).
The sibling asks whether rationals s, u exist, answers ``yes`` or ``no``, and
keeps every dependent "yes" draw.

Draw mix: a quarter independent columns (always ``yes``), a quarter dependent
columns with the target on the line (``yes``), half dependent columns with the
target off the line (``no``), so each label is half the draws and the
determinant alone does not decide the verdict. The target of an independent
draw is a free integer vector, so its coefficients are rational in general.

The DSL trace computes det[c1|c2]; on det ≠ 0 it solves for (s, u) by Cramer's
rule and checks the combination; on det = 0 it computes det[c1|target], and on
0 it writes the multiplier m of c1 (first nonzero component of c1) with u = 0
as the witness, else it stops at the nonzero determinant.

Answers use the canonical sibling notation (STYLE.md §3.1, band-32 §8 B-13):
the labels ``yes`` / ``no``; the question writes vectors ``[a, b]``.
"""

from __future__ import annotations

import random
from fractions import Fraction

from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import (
    Draw,
    SiblingGenerator,
    fmt_q,
    fmt_vec,
    grp,
    par,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace

_QUESTIONS = (
    "Are there rational numbers s and u with s·c1 + u·c2 = target? Data: c1 = {c1}, c2 = {c2}, target = {t}.",
    "Let c1 = {c1}, c2 = {c2} and target = {t}. Do rational s and u exist such that s·c1 + u·c2 = target?",
    "Decide whether target = {t} lies in span(c1, c2) for c1 = {c1}, c2 = {c2}: are there rationals s, u with s·c1 + u·c2 = target?",
    "Given c1 = {c1}, c2 = {c2}, target = {t}, is target = s·c1 + u·c2 for some rational s and u? Answer yes or no.",
    "With c1 = {c1} and c2 = {c2}, can target = {t} be written as s·c1 + u·c2 with s, u rational?",
)


def _ri(rng: random.Random, lo: int, hi: int, nonzero: bool = False) -> int:
    while True:
        v = rng.randint(lo, hi)
        if not nonzero or v != 0:
            return v


def det2(p: list[int], q: list[int]) -> int:
    return p[0] * q[1] - p[1] * q[0]


def in_span(c1: list[int], c2: list[int], target: list[int]) -> bool:
    """Exact membership of target in span(c1, c2) over ℚ, c1 ≠ 0."""
    if det2(c1, c2) != 0:
        return True
    return det2(c1, target) == 0


@GeneratorRegistry.register("span_membership_verdict_32_13")
class SpanMembershipVerdictGenerator(SiblingGenerator):
    STAGE = "32.13"
    BESIDE_OF = "32.11"
    DOMAIN = Domain.ALGEBRA
    FAMILY = "span_membership_verdict"
    LANES = (("span_membership_verdict", "_span_membership_verdict"),)

    def _span_membership_verdict(self, rng: random.Random) -> Draw:
        roll = rng.random()
        while True:
            c1 = [_ri(rng, -6, 6), _ri(rng, -6, 6)]
            if c1 != [0, 0]:
                break
        if roll < 0.25:
            case = "independent"
            while True:
                c2 = [_ri(rng, -6, 6), _ri(rng, -6, 6)]
                if det2(c1, c2) != 0:
                    break
            target = [_ri(rng, -9, 9), _ri(rng, -9, 9)]
        else:
            k = _ri(rng, -3, 3, nonzero=True)
            c2 = [k * c1[0], k * c1[1]]
            if roll < 0.5:
                case = "dependent_on"
                m = _ri(rng, -3, 3, nonzero=True)
                target = [m * c1[0], m * c1[1]]
            else:
                case = "dependent_off"
                while True:
                    target = [_ri(rng, -9, 9), _ri(rng, -9, 9)]
                    if det2(c1, target) != 0:
                        break
        answer = "yes" if in_span(c1, c2, target) else "no"
        question = rng.choice(_QUESTIONS).format(c1=fmt_vec(c1), c2=fmt_vec(c2), t=fmt_vec(target))
        steps, witness = self._trace(question, c1, c2, target, answer)
        branch = {"independent": "det≠0", "dependent_on": "det=0,on", "dependent_off": "det=0,off"}[case]
        data = {
            "c1": c1,
            "c2": c2,
            "target": target,
            "witness": [str(witness[0]), str(witness[1])] if witness else None,
        }
        return Draw(question=question, steps=steps, answer=answer, instance=[c1, c2, target],
                    branch=branch, data=data)

    @staticmethod
    def _trace(question: str, c1, c2, target, answer: str):
        det = det2(c1, c2)
        t = (
            Trace(question, max_lines=10, strict_grounding=True)
            .given(f"c1={fmt_vec(c1)}, c2={fmt_vec(c2)}, target={fmt_vec(target)}")
            .goal("∃ s,u∈ℚ: s·c1+u·c2=target?")
            .route("span")
            .eval(f"det[c1|c2]={par(c1[0])}·{par(c2[1])}−{par(c1[1])}·{par(c2[0])}={fmt_q(det)}")
        )
        if det != 0:
            s_num = target[0] * c2[1] - target[1] * c2[0]
            u_num = c1[0] * target[1] - c1[1] * target[0]
            s, u = Fraction(s_num, det), Fraction(u_num, det)
            steps = (
                t.gate(f"det={fmt_q(det)}≠0 → unique (s,u)")
                .eval(f"s=({par(target[0])}·{par(c2[1])}−{par(target[1])}·{par(c2[0])})÷{par(det)}"
                      f"={fmt_q(s_num)}÷{par(det)}={fmt_q(s)}")
                .eval(f"u=({par(c1[0])}·{par(target[1])}−{par(c1[1])}·{par(target[0])})÷{par(det)}"
                      f"={fmt_q(u_num)}÷{par(det)}={fmt_q(u)}")
                .check(f"{grp(s)}·c1+{grp(u)}·c2=[{fmt_q(s * c1[0] + u * c2[0])}, "
                       f"{fmt_q(s * c1[1] + u * c2[1])}]=target ✓")
                .answer(answer)
                .build()
            )
            return steps, (s, u)
        e = det2(c1, target)
        t = (
            t.gate("det=0 → span=line(c1)")
            .eval(f"det[c1|target]={par(c1[0])}·{par(target[1])}−{par(c1[1])}·{par(target[0])}={fmt_q(e)}")
            .eq_iff("target∈span ↔ det[c1|target]=0")
        )
        if e != 0:
            return t.check(f"{fmt_q(e)}≠0 → no ✓").answer(answer).build(), None
        i = 0 if c1[0] != 0 else 1
        m = Fraction(target[i], c1[i])
        steps = (
            t.eval(f"m={par(target[i])}÷{par(c1[i])}={fmt_q(m)}")
            .check(f"{grp(m)}·c1+0·c2=[{fmt_q(m * c1[0])}, {fmt_q(m * c1[1])}]=target ✓")
            .answer(answer)
            .build()
        )
        return steps, (m, Fraction(0))
