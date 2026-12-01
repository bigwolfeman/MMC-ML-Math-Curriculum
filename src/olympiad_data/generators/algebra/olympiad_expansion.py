"""Stages 12-14 and 22 olympiad algebra expansion generators.

The public traces remain compact DSL.  Question text carries surface variety;
trace text carries semantic state: domains, legal transforms, branches,
equality witnesses, and checked leaves.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.generators.trace_notation import MINUS as _UMINUS

__all__: list[str] = []


def _um(value: int) -> str:
    """Trace integer with UTF-8 minus + thousands separators."""
    return f"{_UMINUS}{abs(value):,}" if value < 0 else f"{value:,}"


def _pterm(value: int) -> str:
    """Trailing additive term ``+3`` / ``−3`` / ```` (empty when 0)."""
    if value == 0:
        return ""
    return f"+{value:,}" if value > 0 else f"{_UMINUS}{abs(value):,}"


def _fac(value: int) -> str:
    """Factor token, parenthesized when negative: ``(−2)`` else ``2``."""
    return f"({_um(value)})" if value < 0 else f"{value:,}"


_BORDER = (-1_000_000, -999_999, -10_000, -9_999, -1_000, -999, -100, -99, -10, -9, -1, 0, 1, 9, 10, 99, 100, 999, 1_000, 9_999, 10_000)
_POS = (1, 2, 3, 4, 9, 10, 11, 99, 100, 101, 999, 1_000, 9_999, 10_000)


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _fmt(value: int | Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return f"{value.numerator:,}"
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value.numerator):,}/{value.denominator:,}"


def _fmt_x_plus(offset: int) -> str:
    if offset == 0:
        return "x"
    if offset > 0:
        return f"x+{_fmt(offset)}"
    return f"x-{_fmt(abs(offset))}"


def _fmt_finite_set(values: set[int]) -> str:
    return "{" + ",".join(_fmt(value) for value in sorted(values)) + "}"


def _poly2(a: int, b: int, c: int) -> str:
    parts: list[str] = []
    for coeff, term in ((a, "x^2"), (b, "x"), (c, "")):
        if coeff == 0:
            continue
        mag = abs(coeff)
        body = term if term and mag == 1 else f"{mag:,}{term}"
        if not parts:
            parts.append(f"-{body}" if coeff < 0 else body)
        else:
            parts.append((" - " if coeff < 0 else " + ") + body)
    return "".join(parts) if parts else "0"


def _question(rng: random.Random, templates: tuple[str, ...], **kwargs: object) -> str:
    return rng.choice(templates).format(**kwargs)


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    problem_types: tuple[str, ...]
    builder: Callable[[str, random.Random], Problem]


class _AlgebraExpansionBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> list[str]:
        return list(self._spec.problem_types)

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self._spec.problem_types)
        if selected not in self._spec.problem_types:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self._spec.problem_types!r}")
        return self._spec.builder(selected, rng)


def _problem(
    *,
    question: str,
    steps: tuple[ReasoningStep, ...],
    answer: str,
    stage: str,
    problem_type: str,
    numeric_answer: float | None = None,
) -> Problem:
    return Problem(
        question_template=question,
        steps=steps,
        answer=answer,
        stage=stage,
        domain=Domain.ALGEBRA,
        problem_type=problem_type,
        difficulty=1.0,
        numeric_answer=numeric_answer,
        symbolic_answer=answer,
    )


_STAGE12_EXPANSION_TYPES = ("core", "edge", "precondition", "alternate")
_STAGE14_FE_TYPES = ("core", "edge", "domain", "degenerate", "finite", "surj", "unique", "reject")

_STAGE12_PROMPTS = {
    "12.9": "a product-form coefficient ledger",
    "12.10": "a linear-divisor remainder query",
    "12.11": "a quadratic root-case audit",
    "12.12": "a real-coefficient conjugate-root product",
    "12.13": "a constant-difference recurrence",
    "12.14": "a root-forced parameter value",
    "12.15": "a residue-preserving move",
    "12.16": "a two-leaf symmetric root computation",
}


def _stage12_case_note(selected: str) -> str:
    return {
        "core": "standard values",
        "edge": "boundary values included",
        "precondition": "legality checked before transform",
        "alternate": "equivalent transform order",
    }[selected]


def _stage12_legal_payload(stage: str) -> str:
    return {
        "12.9": "expand product before comparing coefficients",
        "12.10": "linear divisor remainder equals evaluation at the root",
        "12.11": "root taxonomy follows leading coefficient and discriminant",
        "12.12": "real coefficients pair nonreal conjugate roots",
        "12.13": "constant first difference gives a closed form",
        "12.14": "declared root may be substituted to solve the parameter",
        "12.15": "adding an even increment preserves parity",
        "12.16": "Vieta data determines the symmetric target",
    }[stage]


def _stage12_questions(stage: str) -> tuple[str, ...]:
    # `{data}` is a role-explicit, grounded clause (built by _stage12_data_clause) that
    # states the actual object with each shown value in its role — NOT an opaque
    # "parameters a, b, c" list, and with no decoy operands.
    prompt = _STAGE12_PROMPTS[stage]
    return (
        f"Compute the requested value for {prompt} where {{data}}.",
        f"Resolve {prompt} where {{data}}.",
        f"Find the target from {prompt} where {{data}}.",
        f"Use the legal transform for {prompt} where {{data}}.",
        f"Audit the algebra state for {prompt} where {{data}}, then return the target value.",
        f"Run the checked transform for {prompt} where {{data}}.",
        f"Choose the algebra case that makes {prompt} exact where {{data}}.",
        f"Derive the requested leaf from {prompt} where {{data}}.",
    )


def _pm(v: int) -> str:
    """Signed additive term with clean spacing: ' + 100' / ' - 1,000' (no '+-')."""
    return f" + {v:,}" if v >= 0 else f" - {abs(v):,}"


def _stage12_data_clause(stage: str, a: int, b: int, c: int, r=None, n=None) -> str:
    """Grounded, role-explicit data for each stage-12 question: show exactly the values the
    answer depends on, each in its mathematical role — no opaque 'parameters a,b,c' and no
    decoy operands (e.g. 12.12 shows only |z|, 12.16 shows only the two roots)."""
    A, B, C = _fmt(a), _fmt(b), _fmt(c)
    if stage == "12.9":
        return f"the identity $(x+1)({A}x{_pm(b)}){_pm(c)}=Ax^2+Bx+C$"
    if stage == "12.10":
        return f"$P(x)={_poly2(a, b, c)}$ and divisor $x-({_fmt(r)})$"
    if stage == "12.11":
        return f"the equation ${_poly2(a, b, c)}=0$"
    if stage == "12.12":
        return f"a real-coefficient conjugate root pair with $|z|={B}$"
    if stage == "12.13":
        return f"$u_0={B}$, $u_{{k+1}}=u_k{_pm(a)}$, and target index $n={n}$"
    if stage == "12.14":
        return f"${A}t^2+m{_pm(c)}=0$ with root $t={B}$"
    if stage == "12.15":
        return f"start ${A}$ and finish ${_fmt(a + 2 * b)}$ under moves $x\\to x+2k$"
    if stage == "12.16":
        return f"roots $r,s$ with $r={A}$ and $s={B}$"
    raise ValueError(stage)


def _algebra_builder(stage: str, title: str, strategy: str, cue: str, operation: str, selected: str, rng: random.Random) -> Problem:
    """Stages 12.9-12.16, 2026-07-19 grammar rewrite (band A, _algebra_expansion).

    The fixed signals/legal_transform/case/prove_leaf prose skeleton is gone;
    each stage builds a compact executed trace via trace_dsl.Trace. Answer-collapse
    12.15 is rebuilt as a computed move count / blocked verdict; 12.11 taxonomy is
    stratified (Delta=0 constructed); 12.12 varies the goal; 12.16 is a real
    two-lemma cited chain. Magnitudes capped (answers <=4 digits).
    """
    return {
        "12.9": _a12_9, "12.10": _a12_10, "12.11": _a12_11, "12.12": _a12_12,
        "12.13": _a12_13, "12.14": _a12_14, "12.15": _a12_15, "12.16": _a12_16,
    }[stage](stage, selected, rng)


def _a12_9(stage, selected, rng):
    a = rng.choice([v for v in range(-9, 10) if v not in (0,)])
    b = rng.randint(2, 12)
    c = rng.randint(-12, 12)
    ans = a + (a + b) + (b + c)  # = P(1) = 2a+2b+c
    expr = f"(x+1)({_um(a)}x+{b}){_pterm(c)}"
    q = _question(rng, (
        "In the identity ${e}=Ax^2+Bx+C$, compute $A+B+C$.",
        "Expand ${e}=Ax^2+Bx+C$ and find $A+B+C$.",
        "For ${e}=Ax^2+Bx+C$, what is $A+B+C$?",
    ), e=expr.replace(_UMINUS, "-"))
    t = Trace(q)
    t.given(f"{expr} = Ax²+Bx+C")
    t.goal("A+B+C")
    t.route("expand")
    t.rw(f"(x+1)({_um(a)}x+{b}) = {_um(a)}x²+{b}x+{_um(a)}x+{b} = {_um(a)}x²+{_um(a + b)}x+{b}")
    t.rw(f"{_um(a)}x²+{_um(a + b)}x+{b}{_pterm(c)} = {_um(a)}x²+{_um(a + b)}x+{_um(b + c)}")
    t.eval(f"A+B+C = {_um(a)}+{_um(a + b)}+{_um(b + c)} = {_um(ans)}")
    t.check(f"P(1) = (1+1)({_um(a)}+{b}){_pterm(c)} = 2·{_um(a + b)}{_pterm(c)} = {_um(ans)} ✓")
    t.answer(_um(ans))
    return _problem(question=q, steps=t.build(), answer=_fmt(ans), stage=stage, problem_type=selected, numeric_answer=float(ans))


def _a12_10(stage, selected, rng):
    a = rng.choice([v for v in range(-9, 10) if v != 0])
    b = rng.randint(-12, 12)
    c = rng.randint(-12, 12)
    r = rng.choice([v for v in range(-6, 7) if v != 0])
    val = a * r * r + b * r + c
    quad = f"{_um(a)}x²{_pterm(b)}x{_pterm(c)}"
    div = f"x−{r}" if r > 0 else f"x+{-r}"
    q = _question(rng, (
        "Let $P(x)={quad}$. Find the remainder when $P(x)$ is divided by ${div}$.",
        "What is the remainder of ${quad}$ divided by ${div}$?",
        "Divide $P(x)={quad}$ by ${div}$ and give the remainder.",
    ), quad=quad.replace(_UMINUS, "-"), div=div.replace(_UMINUS, "-"))
    t = Trace(q)
    t.given(f"P(x)={quad}, divisor {div}")
    t.goal("remainder")
    t.gate(f"deg({div})=1")
    t.use(f"rem_thm(P, {div})", f"rem = P({_um(r)})")
    t.eval(f"P({_um(r)}) = {_um(a)}·{_um(r)}²{_pterm(b)}·{_um(r)}{_pterm(c)} = {_um(a * r * r)}{_pterm(b * r)}{_pterm(c)} = {_um(val)}")
    t.check(f"Horner: ({_um(a)}·{_um(r)}{_pterm(b)})·{_um(r)}{_pterm(c)} = {_um(a * r + b)}·{_um(r)}{_pterm(c)} = {_um(val)} ✓")
    t.answer(_um(val))
    return _problem(question=q, steps=t.build(), answer=_fmt(val), stage=stage, problem_type=selected, numeric_answer=float(val))


def _a12_11(stage, selected, rng):
    roll = rng.random()
    if roll < 0.2:  # linear
        b = rng.choice([v for v in range(-9, 10) if v != 0])
        c = rng.randint(-12, 12)
        expr = f"{_um(b)}x{_pterm(c)}"
        q = _question(rng, (
            "Classify the roots of ${e}=0$ viewed as $ax^2+bx+c=0$ with $a=0$ (two_real / repeated / no_real / linear).",
            "Viewing ${e}=0$ as a degenerate quadratic ($a=0$), classify its roots.",
        ), e=expr.replace(_UMINUS, "-"))
        t = Trace(q)
        t.given(f"{expr}=0, a=0")
        t.goal("root type")
        t.route("taxonomy")
        t.case("a=0 → not quadratic")
        t.eval(f"{_um(b)}x={_um(-c)} → x={_fmt(Fraction(-c, b))}, one root")
        t.check(f"{_um(b)}·{_fmt(Fraction(-c, b))}{_pterm(c)} = 0 ✓ (1 root, deg=1)")
        t.qed("a=0 → linear")
        t.answer("linear")
        return _problem(question=q, steps=t.build(), answer="linear", stage=stage, problem_type=selected)
    a = rng.choice([v for v in range(1, 6)] + [-v for v in range(1, 6)])
    if roll < 0.45:  # repeated: construct Δ=0 -> c = b²/(4a); need integer
        h = rng.choice([v for v in range(-6, 7) if v != 0])  # root = -b/2a; pick via (a x - a h)... use (x-h)^2 scaled
        # a(x-h)^2 = a x^2 -2ah x + a h^2
        b, c = -2 * a * h, a * h * h
        tax = "repeated"
    elif roll < 0.75:  # two_real
        b = rng.choice([v for v in range(-9, 10)])
        c = rng.choice([v for v in range(-9, 10)])
        while b * b - 4 * a * c <= 0:
            b = rng.choice([v for v in range(-9, 10)])
            c = rng.choice([v for v in range(-9, 10) if v != 0])
        tax = "two_real"
    else:  # no_real
        b = rng.choice([v for v in range(-9, 10)])
        c = rng.choice([v for v in range(-9, 10)])
        while b * b - 4 * a * c >= 0:
            b = rng.choice([v for v in range(-9, 10)])
            c = rng.choice([v for v in range(1, 10)]) * (1 if a > 0 else -1)
        tax = "no_real"
    disc = b * b - 4 * a * c
    expr = f"{_um(a)}x²{_pterm(b)}x{_pterm(c)}"
    q = _question(rng, (
        "Classify the roots of ${e}=0$ (two_real / repeated / no_real / linear).",
        "How many real roots does ${e}=0$ have (two_real / repeated / no_real / linear)?",
        "Determine the root type of ${e}=0$.",
    ), e=expr.replace(_UMINUS, "-"))
    t = Trace(q)
    t.given(f"{expr}=0")
    t.goal("root type")
    t.route("taxonomy")
    t.gate(f"a={_um(a)}≠0 → quadratic")
    t.eval(f"Δ = ({_um(b)})²−4·{_um(a)}·{_um(c)} = {_um(b * b)}−{_um(4 * a * c)} = {_um(disc)}")
    rel = ">0" if disc > 0 else "=0" if disc == 0 else "<0"
    t.case(f"Δ={_um(disc)}{rel} → {tax}")
    t.check(f"b²={_um(b * b)}, 4ac={_um(4 * a * c)} → Δ={_um(disc)}{rel} ✓")
    t.qed(f"a≠0 ∧ Δ{rel} → {tax}")
    t.answer(tax)
    return _problem(question=q, steps=t.build(), answer=tax, stage=stage, problem_type=selected)


def _a12_12(stage, selected, rng):
    p = rng.choice([v for v in range(-12, 13) if v != 0])
    qq = rng.randint(1, 12)
    goal = rng.choice(("c", "b", "P1"))
    cc = p * p + qq * qq
    bb = -2 * p
    if goal == "c":
        ans = cc
        gtext, gword = "constant coefficient c", "constant coefficient"
    elif goal == "b":
        ans = bb
        gtext, gword = "linear coefficient b", "linear coefficient"
    else:
        ans = 1 + bb + cc
        gtext, gword = "P(1)", "value P(1)"
    zt = f"{_um(p)}+{qq}i" if True else ""
    zt = f"{_um(p)}{'+' if qq >= 0 else '−'}{abs(qq)}i"
    q = _question(rng, (
        "A monic quadratic with real coefficients has root $z={z}$. Find its {gw}.",
        "The monic real quadratic $P$ has root $z={z}$. Compute its {gw}.",
        "Given a monic real-coefficient quadratic with root $z={z}$, find the {gw}.",
    ), z=zt.replace(_UMINUS, "-"), gw=gword)
    t = Trace(q)
    t.given(f"monic real quadratic, root z={zt}")
    t.goal(gtext)
    t.use("conj_root(z)", f"z̄={_um(p)}{'−' if qq >= 0 else '+'}{abs(qq)}i also a root")
    if goal == "c":
        t.eval(f"c = z·z̄ = {_um(p)}²+{qq}² = {_um(p * p)}+{qq * qq} = {_um(cc)}")
    elif goal == "b":
        t.eval(f"b = −(z+z̄) = −2·{_um(p)} = {_um(bb)}")
    else:
        t.eval(f"b = −2·{_um(p)} = {_um(bb)}; c = {_um(p)}²+{qq}² = {_um(cc)}")
        t.eval(f"P(1) = 1{_pterm(bb)}{_pterm(cc)} = {_um(ans)}")
    t.check(f"Δ = ({_um(bb)})²−4·{_um(cc)} = {_um(bb * bb)}−{_um(4 * cc)} = {_um(bb * bb - 4 * cc)} < 0 ✓")
    t.answer(_um(ans))
    return _problem(question=q, steps=t.build(), answer=_fmt(ans), stage=stage, problem_type=selected, numeric_answer=float(ans))


def _a12_13(stage, selected, rng):
    first = rng.choice([v for v in range(-99, 100) if v != 0])
    d = rng.choice([v for v in range(-12, 13) if v != 0])
    n = rng.randint(3, 12)
    ans = first + n * d
    q = _question(rng, (
        "$u_0={f}$ and $u_{{k+1}}=u_k{pd}$. Compute $u_{{{n}}}$.",
        "A sequence has $u_0={f}$ and $u_{{k+1}}=u_k{pd}$. Find $u_{{{n}}}$.",
        "Given $u_0={f}$, $u_{{k+1}}=u_k{pd}$, evaluate $u_{{{n}}}$.",
    ), f=_fmt(first), pd=(f"+{d}" if d > 0 else f"-{-d}"), n=n)
    t = Trace(q)
    t.given(f"u_0={_um(first)}, u_(k+1)=u_k{_pterm(d)}")
    t.goal(f"u_{n}")
    t.route("closed_form")
    t.rw(f"u_n = u_0+n·d, d={_um(d)}")
    t.eval(f"u_{n} = {_um(first)}+{n}·{_um(d)} = {_um(first)}{_pterm(n * d)} = {_um(ans)}")
    t.check(f"u_1 = {_um(first)}{_pterm(d)} = {_um(first + d)}; {_um(first + d)}+{n - 1}·{_um(d)} = {_um(ans)} ✓")
    t.answer(_um(ans))
    return _problem(question=q, steps=t.build(), answer=_fmt(ans), stage=stage, problem_type=selected, numeric_answer=float(ans))


def _a12_14(stage, selected, rng):
    a = rng.choice([v for v in range(-9, 10) if v != 0])
    c = rng.randint(-18, 18)
    root = rng.choice([v for v in range(-6, 7) if v != 0])
    m = -a * root * root - c
    q = _question(rng, (
        "For which $m$ does ${a}t^2+m{pc}=0$ have root $t={r}$?",
        "Find $m$ so that ${a}t^2+m{pc}=0$ is satisfied by $t={r}$.",
        "Determine $m$ if $t={r}$ solves ${a}t^2+m{pc}=0$.",
    ), a=_fmt(a), pc=(f"+{c}" if c > 0 else f"-{-c}" if c < 0 else ""), r=_fmt(root))
    t = Trace(q)
    t.given(f"{_um(a)}t²+m{_pterm(c)}=0, root t={_um(root)}")
    t.goal("m")
    t.route("substitute_root")
    t.sub(f"t={_um(root)} → {_um(a)}·({_um(root)})²+m{_pterm(c)}=0")
    t.rw(f"{_um(a * root * root)}+m{_pterm(c)}=0 → m{_pterm(a * root * root + c)}=0")
    t.rw(f"m = {_um(m)}")
    t.check(f"{_um(a)}·{_um(root * root)}{_pterm(m)}{_pterm(c)} = {_um(a * root * root)}{_pterm(m + c)} = 0 ✓")
    t.answer(_um(m))
    return _problem(question=q, steps=t.build(), answer=_fmt(m), stage=stage, problem_type=selected, numeric_answer=float(m))


def _a12_15(stage, selected, rng):
    s = rng.choice([v for v in range(-20, 21)])
    if rng.random() < 0.15:  # blocked (parity mismatch)
        f = s + rng.choice([v for v in range(-19, 20) if v % 2 == 1])
        q = _question(rng, (
            "Moves change $x$ by $+2$ or $-2$. Starting at ${s}$, can you reach ${f}$? Give the minimum number of moves, or \"blocked\".",
            "From ${s}$, using steps of $\\pm2$, reach ${f}$ in the fewest moves — or state \"blocked\".",
        ), s=_fmt(s), f=_fmt(f))
        t = Trace(q)
        t.given(f"moves x→x±2, start {_um(s)}, target {_um(f)}")
        t.goal("min moves ∨ blocked")
        t.route("parity_count")
        t.fact("F1", f"{_um(f)}−({_um(s)}) = {_um(f - s)}")
        t.gate(f"2∣{_um(f - s)}? {_um(abs(f - s))} odd ✗", cites=["F1"])
        t.rw(f"x mod 2 invariant: {_um(s)}→{s % 2}, {_um(f)}→{f % 2}")
        t.qed(f"{s % 2}≠{f % 2} → unreachable")
        t.answer("blocked")
        return _problem(question=q, steps=t.build(), answer="blocked", stage=stage, problem_type=selected)
    f = s + 2 * rng.choice([v for v in range(-15, 16) if v != 0])
    ans = abs(f - s) // 2
    q = _question(rng, (
        "Moves change $x$ by $+2$ or $-2$. Starting at ${s}$, what is the minimum number of moves to reach ${f}$?",
        "Using steps of $\\pm2$, how few moves take ${s}$ to ${f}$?",
        "From ${s}$, reach ${f}$ using $\\pm2$ steps in the fewest moves.",
    ), s=_fmt(s), f=_fmt(f))
    t = Trace(q)
    t.given(f"moves x→x±2, start {_um(s)}, target {_um(f)}")
    t.goal("min moves")
    t.route("parity_count")
    t.fact("F1", f"{_um(f)}−({_um(s)}) = {_um(f - s)}")
    t.gate(f"2∣{_um(f - s)} ✓", cites=["F1"])
    t.eval(f"|{_um(f - s)}|÷2 = {ans}")
    t.check(f"{_um(s)}{_pterm(f - s)} = {_um(f)}; {ans} moves ✓")
    t.answer(str(ans))
    return _problem(question=q, steps=t.build(), answer=str(ans), stage=stage, problem_type=selected, numeric_answer=float(ans))


def _a12_16(stage, selected, rng):
    r0 = rng.choice([v for v in range(-9, 10) if v != 0])
    s0 = rng.choice([v for v in range(-9, 10) if v != 0])
    # r and s are symmetric in the question; the check line names r the smaller root.
    r0, s0 = sorted((r0, s0))
    S, P = r0 + s0, r0 * s0
    sq = S * S - 2 * P  # r^2+s^2
    ans = sq * sq - 2 * P * P  # r^4+s^4
    q = _question(rng, (
        "Real numbers $r,s$ satisfy $r+s={S}$ and $rs={P}$. Compute $r^4+s^4$.",
        "If $r+s={S}$ and $rs={P}$, find $r^4+s^4$.",
        "Given the symmetric data $r+s={S}$, $rs={P}$, evaluate $r^4+s^4$.",
    ), S=_fmt(S), P=_fmt(P))
    t = Trace(q)
    t.given(f"r+s={_um(S)}, rs={_um(P)}")
    t.goal("r⁴+s⁴")
    t.use("sym_id(r,s)", "r²+s² = (r+s)²−2rs")
    t.fact("F1", f"r²+s² = ({_um(S)})²−2·{_fac(P)} = {_um(S * S)}−{_fac(2 * P)} = {_um(sq)}")
    t.use("sym_id(r²,s²)", "r⁴+s⁴ = (r²+s²)²−2(rs)²")
    t.eval(f"r⁴+s⁴ = ({_um(sq)})²−2·({_um(P)})² = {_um(sq * sq)}−{_um(2 * P * P)} = {_um(ans)}  [F1]")
    t.check(f"r={_um(r0)}, s={_um(s0)}: {_um(r0 ** 4)}+{_um(s0 ** 4)} = {_um(ans)} ✓")
    t.answer(_um(ans))
    return _problem(question=q, steps=t.build(), answer=_fmt(ans), stage=stage, problem_type=selected, numeric_answer=float(ans))


def _ineq_builder(stage: str, title: str, strategy: str, cue: str, selected: str, rng: random.Random) -> Problem:
    """Stages 13.9-13.16, 2026-07-19 grammar rewrite (band A, _ineq_expansion).

    The old fixed 11-line liturgy skeleton (one prose template, ``answer=f(lane)``,
    five constant-verdict stages) is gone. Each stage now EXECUTES its named
    theorem on sampled data and returns a COMPUTED number (gap / slack / degree /
    extremum / Schur value), verifiable from the question alone. ``selected`` is
    kept as problem_type but now controls only the sampling stratum
    (generic / equality / reject), not a distinct trace shape.
    """
    # Strata are SAMPLED (~70% generic / ~15% equality / ~15% reject), not derived
    # from the lane: a lane must never collapse to one constant answer. Builders
    # that lack an equality or reject notion treat that stratum as generic.
    roll = rng.random()
    stratum = "equality" if roll < 0.15 else ("reject" if roll < 0.30 else "generic")
    builder = {
        "13.9": _b13_9,
        "13.10": _b13_10,
        "13.11": _b13_11,
        "13.12": _b13_12,
        "13.13": _b13_13,
        "13.14": _b13_14,
        "13.15": _b13_15,
        "13.16": _b13_16,
    }[stage]
    return builder(stage, selected, stratum, rng)


def _b13_9(stage: str, selected: str, stratum: str, rng: random.Random) -> Problem:
    """Weighted AM-GM with coefficients on BOTH terms (distinct from 13.1)."""
    a = rng.randint(2, 6)
    m = rng.randint(2, 9)
    if rng.random() < 0.5:
        # additive form: a*x + k/x, k = a*m^2 so the two terms balance at x=m
        k = a * m * m
        answer = 2 * a * m
        q = _question(rng, (
            "For $x>0$, find the minimum of ${a}x + {k}/x$.",
            "Use weighted AM-GM to minimize ${a}x + {k}/x$ for positive $x$.",
            "Find the sharp lower bound of ${a}x + {k}/x$ over $x>0$.",
            "For positive $x$, where is ${a}x + {k}/x$ smallest and what is its value?",
            "Minimize the weighted sum ${a}x + {k}/x$ ($x>0$).",
        ), a=a, k=k)
        t = Trace(q)
        t.given(f"x>0, f(x)={a}x+{k:,}/x")
        t.goal("min f")
        t.use(f"am_gm({a}x, {k:,}/x)", f"{a}x+{k:,}/x ≥ 2√({a}x·{k:,}/x) = 2√{a * k:,}")
        t.eval(f"2√{a * k:,} = 2·{a * m:,} = {answer:,}")
        t.eq_iff(f"{a}x={k:,}/x ← x² = {k:,}/{a} = {m * m:,} → x={m}")
        t.check(f"f({m}) = {a * m:,}+{a * m:,} = {answer:,} ✓")
        t.answer(f"{answer:,}")
        return _problem(question=q, steps=t.build(), answer=str(answer), stage=stage, problem_type=selected, numeric_answer=float(answer))
    # constraint form: min a*x + y subject to xy = P, balance at (m, a*m)
    x0, y0 = m, a * m
    P = x0 * y0
    answer = 2 * y0
    q = _question(rng, (
        "For $x,y>0$ with $xy={P}$, find the minimum of ${a}x+y$.",
        "Minimize ${a}x+y$ subject to $x,y>0$ and $xy={P}$.",
        "Find the sharp lower bound of ${a}x+y$ under the constraint $xy={P}$ ($x,y>0$).",
        "For positive $x,y$ with product ${P}$, minimize ${a}x+y$.",
        "Where is ${a}x+y$ smallest for $x,y>0$, $xy={P}$, and what is its value?",
    ), a=a, P=P)
    t = Trace(q)
    t.given(f"x,y>0, xy={P:,}, f={a}x+y")
    t.goal("min f")
    t.use(f"am_gm({a}x, y)", f"{a}x+y ≥ 2√({a}x·y) = 2√({a}·{P:,})")
    t.eval(f"2√{a * P:,} = 2·{y0:,} = {answer:,}")
    t.eq_iff(f"{a}x=y ← x²={P:,}/{a}={x0 * x0:,} → x={x0}, y={y0:,}")
    t.check(f"{x0}·{y0:,} = {P:,} ✓; f = {y0:,}+{y0:,} = {answer:,} ✓")
    t.answer(f"{answer:,}")
    return _problem(question=q, steps=t.build(), answer=str(answer), stage=stage, problem_type=selected, numeric_answer=float(answer))


def _b13_10(stage: str, selected: str, stratum: str, rng: random.Random) -> Problem:
    """Cauchy/Engel gap, computed. answer = gap (0 on the equality stratum)."""
    def _sample():
        aa, bb = rng.randint(1, 6), rng.randint(1, 6)
        xx = rng.choice([d for d in range(1, aa * aa + 1) if aa * aa % d == 0])
        yy = rng.choice([d for d in range(1, bb * bb + 1) if bb * bb % d == 0])
        return aa, bb, xx, yy

    a, b, x, y = _sample()
    if stratum == "equality":
        b, x, y = a, x, x  # a/x = b/y  =>  gap 0
    else:
        tries = 0
        while a * y == b * x and tries < 25:  # keep gap 0 to the equality stratum only
            a, b, x, y = _sample()
            tries += 1
    S = a * a // x + b * b // y
    L = S * (x + y)
    R = (a + b) ** 2
    gap = L - R
    q = _question(rng, (
        "For $a={a}$, $b={b}$, $x={x}$, $y={y}$ ($x,y>0$), compute the Cauchy gap $(a^2/x+b^2/y)(x+y)-(a+b)^2$.",
        "With $a={a}$, $b={b}$, $x={x}$, $y={y}$, evaluate $(a^2/x+b^2/y)(x+y)-(a+b)^2$.",
        "Compute the Cauchy-Schwarz slack $(a^2/x+b^2/y)(x+y)-(a+b)^2$ at $a={a}$, $b={b}$, $x={x}$, $y={y}$.",
        "For $x,y>0$ with $a={a}$, $b={b}$, $x={x}$, $y={y}$, find $(a^2/x+b^2/y)(x+y)-(a+b)^2$.",
    ), a=a, b=b, x=x, y=y)
    t = Trace(q)
    t.given(f"a={a}, b={b}, x={x}, y={y}; x,y>0")
    t.goal("(a²/x+b²/y)(x+y) − (a+b)²")
    t.gate(f"x+y = {x}+{y} = {x + y} > 0")
    t.use("cauchy[(a/√x,b/√y)·(√x,√y)]", "(a²/x+b²/y)(x+y) ≥ (a+b)²")
    t.eval(f"a²/x+b²/y = {a * a}/{x}+{b * b}/{y} = {S}")
    t.eval(f"(a²/x+b²/y)(x+y) = {S}·{x + y} = {L}")
    t.eval(f"(a+b)² = {a + b}² = {R}")
    rel = "=" if gap == 0 else ">"
    t.gap(f"{L}−{R} = {gap} {rel} 0")
    if gap == 0:
        t.check(f"a·y=b·x? {a}·{y} = {a * y} = {b}·{x} ✓ ↔ gap 0 = 0 ✓")
    else:
        t.check(f"a·y=b·x? {a}·{y} = {a * y} ≠ {b}·{x} = {b * x} ✗ ↔ gap {gap} > 0 ✓")
    t.answer(str(gap))
    return _problem(question=q, steps=t.build(), answer=str(gap), stage=stage, problem_type=selected, numeric_answer=float(gap))


def _b13_11(stage: str, selected: str, stratum: str, rng: random.Random) -> Problem:
    """Jensen midpoint-convexity gap for f=x^2. answer = (q-p)^2/4."""
    p = rng.randint(-9, 9)
    qv = p + 2 * rng.randint(1, 12)  # same parity, distinct
    mid = (p + qv) // 2
    half = (p * p + qv * qv) // 2
    gap = half - mid * mid
    q = _question(rng, (
        "For the convex $f(x)=x^2$ with $p={p}$, $q={q}$, compute the Jensen gap $(f(p)+f(q))/2-f((p+q)/2)$.",
        "With $f(x)=x^2$, $p={p}$, $q={q}$, evaluate $(f(p)+f(q))/2-f((p+q)/2)$.",
        "Compute the midpoint-convexity gap of $f(x)=x^2$ at $p={p}$, $q={q}$.",
        "For $f(x)=x^2$, $p={p}$, $q={q}$, find $(f(p)+f(q))/2-f((p+q)/2)$.",
    ), p=p, q=qv)
    t = Trace(q)
    t.given(f"f(x)=x², p={_um(p)}, q={_um(qv)}")
    t.goal("(f(p)+f(q))/2 − f((p+q)/2)")
    t.use("jensen(x²)", "(f(p)+f(q))/2 ≥ f((p+q)/2)")
    t.eval(f"(p+q)/2 = {_um(p + qv)}/2 = {_um(mid)}; f({_um(mid)}) = {mid * mid:,}")
    t.eval(f"(f({_um(p)})+f({_um(qv)}))/2 = ({p * p:,}+{qv * qv:,})/2 = {p * p + qv * qv:,}/2 = {half:,}")
    t.gap(f"{half:,}−{mid * mid:,} = {gap:,} ≥ 0")
    t.check(f"(q−p)²/4 = {_um(qv - p)}²/4 = {(qv - p) ** 2:,}/4 = {gap:,} ✓")
    t.answer(f"{gap:,}")
    return _problem(question=q, steps=t.build(), answer=str(gap), stage=stage, problem_type=selected, numeric_answer=float(gap))


def _b13_12(stage: str, selected: str, stratum: str, rng: random.Random) -> Problem:
    """Schur (t=1) expression EVALUATED at (x,y,z)>=0. answer = S >= 0."""
    if stratum == "equality":
        x = rng.randint(1, 6)
        y = x
        z = rng.randint(0, 6)
    else:
        vals = rng.sample(range(0, 8), 3)
        x, y, z = vals
    t1 = x * (x - y) * (x - z)
    t2 = y * (y - x) * (y - z)
    t3 = z * (z - x) * (z - y)
    S = t1 + t2 + t3
    q = _question(rng, (
        "Let $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$. Compute $S$ at $(x,y,z)=({x},{y},{z})$.",
        "Evaluate the Schur expression $x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$ at $({x},{y},{z})$.",
        "For $(x,y,z)=({x},{y},{z})$, compute $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$.",
        "Find $S = x(x-y)(x-z)+y(y-x)(y-z)+z(z-x)(z-y)$ when $(x,y,z)=({x},{y},{z})$.",
    ), x=x, y=y, z=z)
    t = Trace(q)
    t.given(f"S = x(x−y)(x−z)+y(y−x)(y−z)+z(z−x)(z−y), (x,y,z)=({x},{y},{z})")
    t.goal(f"S({x},{y},{z})")
    t.use("schur(t=1)", "x,y,z≥0 → S ≥ 0")
    t.eval(f"{x}({x}−{y})({x}−{z}) = {x}·{_fac(x - y)}·{_fac(x - z)} = {_um(t1)}")
    t.eval(f"{y}({y}−{x})({y}−{z}) = {y}·{_fac(y - x)}·{_fac(y - z)} = {_um(t2)}")
    t.eval(f"{z}({z}−{x})({z}−{y}) = {z}·{_fac(z - x)}·{_fac(z - y)} = {_um(t3)}")
    t.eval(f"S = {_um(t1)}{_pterm(t2)}{_pterm(t3)} = {_um(S)}")
    t.check(f"S = {_um(S)} ≥ 0 ✓ (schur t=1, x,y,z≥0)")
    t.answer(f"{_um(S)}")
    return _problem(question=q, steps=t.build(), answer=str(S), stage=stage, problem_type=selected, numeric_answer=float(S))


def _b13_13(stage: str, selected: str, stratum: str, rng: random.Random) -> Problem:
    """SOS identity q = a^2+b^2+c^2-ab-bc-ca, executed both ways. answer = q."""
    if stratum == "equality":
        a = rng.randint(1, 7)
        b = c = a  # q = 0
    else:
        a, b, c = (rng.randint(0, 9) for _ in range(3))
    sq1, sq2, sq3 = (a - b) ** 2, (b - c) ** 2, (c - a) ** 2
    q_val = (sq1 + sq2 + sq3) // 2
    S1 = a * a + b * b + c * c
    S2 = a * b + b * c + c * a
    q = _question(rng, (
        "Let $q = a^2+b^2+c^2-ab-bc-ca$. Using its sum-of-squares form, compute $q$ at $(a,b,c)=({a},{b},{c})$.",
        "Compute $q = a^2+b^2+c^2-ab-bc-ca$ at $(a,b,c)=({a},{b},{c})$ via its SOS form.",
        "For $(a,b,c)=({a},{b},{c})$, evaluate $q = a^2+b^2+c^2-ab-bc-ca$.",
        "Find $q = a^2+b^2+c^2-ab-bc-ca$ when $(a,b,c)=({a},{b},{c})$.",
    ), a=a, b=b, c=c)
    t = Trace(q)
    t.given(f"q = a²+b²+c²−ab−bc−ca, (a,b,c)=({a},{b},{c})")
    t.goal(f"q({a},{b},{c})")
    t.use("sos(a,b,c)", "q = ((a−b)²+(b−c)²+(c−a)²)/2 ≥ 0")
    t.eval(f"({a}−{b})² = {sq1:,}, ({b}−{c})² = {sq2:,}, ({c}−{a})² = {sq3:,}")
    t.eval(f"q = ({sq1:,}+{sq2:,}+{sq3:,})/2 = {sq1 + sq2 + sq3:,}/2 = {q_val:,}")
    t.check(f"{a * a:,}+{b * b:,}+{c * c:,}−{a * b:,}−{b * c:,}−{c * a:,} = {S1:,}−{S2:,} = {q_val:,} ✓")
    t.answer(f"{q_val:,}")
    return _problem(question=q, steps=t.build(), answer=str(q_val), stage=stage, problem_type=selected, numeric_answer=float(q_val))


def _b13_14(stage: str, selected: str, stratum: str, rng: random.Random) -> Problem:
    """Homogeneity degree via a scale test. answer = degree in {1,2,3} or 'not homogeneous'."""
    p, qy, tsc = rng.randint(1, 5), rng.randint(1, 5), rng.choice((2, 3))
    if stratum == "reject":
        a = rng.randint(2, 5)
        expr = f"x²{_pterm(a)}x"
        fpq = p * p + a * p
        ftq = (tsc * p) ** 2 + a * (tsc * p)
        ratio_num, ratio_den = ftq, fpq
        q = _question(rng, (
            "Is $f(x,y)=x^2+{a}x$ homogeneous? Use the test point $({p},{q})$ and scale $t={t}$.",
            "Test $f(x,y)=x^2+{a}x$ for homogeneity at $({p},{q})$ with scale $t={t}$.",
            "Determine the homogeneity degree of $f(x,y)=x^2+{a}x$ via $({p},{q})$, $t={t}$.",
        ), a=a, p=p, q=qy, t=tsc)
        t = Trace(q)
        t.given(f"f(x,y)=x²{_pterm(a)}x, test ({p},{qy}), scale t={tsc}")
        t.goal("homogeneity degree d")
        t.route("scale_test")
        t.eval(f"f({p},{qy}) = {p * p:,}+{a * p:,} = {fpq:,}")
        t.eval(f"f({tsc * p},{tsc * qy}) = {(tsc * p) ** 2:,}+{a * tsc * p:,} = {ftq:,}")
        t.rw(f"{ftq:,}/{fpq:,} ∉ {{{tsc}¹,{tsc}²,{tsc}³}} → d undefined")
        t.check(f"{tsc}²·{fpq:,} = {tsc * tsc * fpq:,} ≠ {ftq:,} ✓")
        t.answer("not homogeneous")
        return _problem(question=q, steps=t.build(), answer="not homogeneous", stage=stage, problem_type=selected)
    a, b = rng.randint(1, 5), rng.randint(1, 5)
    d = rng.choice((1, 2, 3))
    if d == 1:
        expr = f"{a}x+{b}y"
        fpq = a * p + b * qy
    elif d == 2:
        expr = f"{a}x²+{b}xy"
        fpq = a * p * p + b * p * qy
    else:
        expr = f"{a}x³+{b}xy²"
        fpq = a * p ** 3 + b * p * qy * qy
    ftq = fpq * (tsc ** d)
    q = _question(rng, (
        "Is $f(x,y)={expr}$ homogeneous? Find its degree using test point $({p},{q})$ and scale $t={t}$.",
        "Find the homogeneity degree of $f(x,y)={expr}$ via the test point $({p},{q})$, scale $t={t}$.",
        "Use the scale test at $({p},{q})$, $t={t}$ to find the degree of $f(x,y)={expr}$.",
        "For $f(x,y)={expr}$, determine its homogeneity degree with $({p},{q})$ and $t={t}$.",
    ), expr=expr.replace("²", "^2").replace("³", "^3"), p=p, q=qy, t=tsc)
    t = Trace(q)
    t.given(f"f(x,y)={expr}, test ({p},{qy}), scale t={tsc}")
    t.goal("homogeneity degree d")
    t.route("scale_test")
    t.eval(f"f({p},{qy}) = {fpq:,}")
    t.eval(f"f({tsc * p},{tsc * qy}) = {ftq:,}")
    t.rw(f"{ftq:,}/{fpq:,} = {tsc ** d:,} = {tsc}{'¹²³'[d - 1]} → d={d}")
    t.check(f"t^d·f({p},{qy}) = {tsc ** d:,}·{fpq:,} = {ftq:,} = f({tsc * p},{tsc * qy}) ✓")
    t.answer(str(d))
    return _problem(question=q, steps=t.build(), answer=str(d), stage=stage, problem_type=selected, numeric_answer=float(d))


def _b13_15(stage: str, selected: str, stratum: str, rng: random.Random) -> Problem:
    """Boundary/equality audit as computed slack of xy <= (x+y)^2/4. answer = (x-y)^2/4."""
    base = rng.randint(1, 12)
    if stratum == "equality":
        x = y = base
    else:
        half_gap = rng.randint(1, 8)
        x, y = base, base + 2 * half_gap  # same parity => integer slack
    xy = x * y
    rhs = (x + y) ** 2 // 4
    slack = (x - y) ** 2 // 4
    q = _question(rng, (
        "Audit the bound $xy \\le (x+y)^2/4$ at $(x,y)=({x},{y})$: compute the slack.",
        "Compute the slack of $xy \\le (x+y)^2/4$ at $(x,y)=({x},{y})$.",
        "For $(x,y)=({x},{y})$, find the slack in $xy \\le (x+y)^2/4$.",
        "How far is $(x,y)=({x},{y})$ from equality in $xy \\le (x+y)^2/4$? Give the slack.",
    ), x=x, y=y)
    t = Trace(q)
    t.given(f"bound xy ≤ (x+y)²/4, (x,y)=({x},{y})")
    t.goal(f"slack at ({x},{y})")
    t.use("am_gm(x,y)", "xy ≤ (x+y)²/4")
    t.eval(f"xy = {x}·{y} = {xy:,}")
    t.eval(f"(x+y)²/4 = {x + y:,}²/4 = {(x + y) ** 2:,}/4 = {rhs:,}")
    t.gap(f"{rhs:,}−{xy:,} = {slack:,}")
    if x == y:
        t.eq_iff(f"x=y ← {x}={y} ✓ (consistent: gap=0)")
    else:
        t.eq_iff(f"x=y ← {x}≠{y} ✗ (consistent: gap>0)")
    t.check(f"(x−y)²/4 = {_fac(x - y)}²/4 = {(x - y) ** 2:,}/4 = {slack:,} ✓")
    t.answer(f"{slack:,}")
    return _problem(question=q, steps=t.build(), answer=str(slack), stage=stage, problem_type=selected, numeric_answer=float(slack))


def _b13_16(stage: str, selected: str, stratum: str, rng: random.Random) -> Problem:
    """Family recognition: route the tactic forced by goal SHAPE, then EXECUTE it.

    answer = ``tactic: value`` composite (both selection and execution graded).
    """
    shape = rng.choice(("am_gm", "engel", "sq_nonneg"))
    if shape == "am_gm":
        m = rng.randint(2, 12)
        k = m * m
        val = 2 * m
        q = _question(rng, (
            "For $x>0$, select the tactic in $\\{{am\\_gm, engel, sq\\_nonneg\\}}$ that solves $\\min\\,(x + {k}/x)$, and give the minimum.",
            "Choose the tactic (am_gm / engel / sq_nonneg) for $\\min\\,(x + {k}/x)$ over $x>0$, then give the minimum.",
            "For $x>0$, route $\\min\\,(x + {k}/x)$ to a tactic and report the minimum value.",
        ), k=k)
        t = Trace(q)
        t.given(f"x>0, target min x+{k:,}/x")
        t.goal("tactic ∈ {am_gm, engel, sq_nonneg} + min")
        t.route("am_gm")
        t.use(f"am_gm(x, {k:,}/x)", f"x+{k:,}/x ≥ 2√{k:,} = 2·{m} = {val}")
        t.check(f"x={m}: {m}+{m} = {val} ✓")
        ans = f"am_gm: {val}"
    elif shape == "engel":
        a, b, g = rng.randint(1, 5), rng.randint(1, 5), rng.randint(1, 4)
        s = (a + b) * g
        val = (a + b) * g * g
        ag, bg = a * g, b * g
        q = _question(rng, (
            "For $x,y>0$ with $x+y={s}$, select the tactic that solves $\\min\\,(x^2/{a} + y^2/{b})$, and give the minimum.",
            "Choose the tactic (am_gm / engel / sq_nonneg) for $\\min\\,(x^2/{a} + y^2/{b})$ with $x+y={s}$, then give the minimum.",
            "For $x,y>0$, $x+y={s}$, route $\\min\\,(x^2/{a} + y^2/{b})$ to a tactic and report the minimum.",
        ), a=a, b=b, s=s)
        t = Trace(q)
        t.given(f"x,y>0, x+y={s:,}, target min x²/{a}+y²/{b}")
        t.goal("tactic ∈ {am_gm, engel, sq_nonneg} + min")
        t.route("engel")
        t.use(f"engel(x²/{a}, y²/{b})", f"x²/{a}+y²/{b} ≥ (x+y)²/({a}+{b}) = {s:,}²/{a + b} = {val:,}")
        t.check(f"x={ag:,}, y={bg:,}: {ag * ag:,}/{a}+{bg * bg:,}/{b} = {a * g * g:,}+{b * g * g:,} = {val:,} ✓")
        ans = f"engel: {val}"
    else:
        h = rng.randint(1, 8)
        r = rng.randint(-9, 9)
        bcoef, ccoef = -2 * h, r + h * h
        val = r
        expr = f"x²{_pterm(bcoef)}x{_pterm(ccoef)}"
        q = _question(rng, (
            "Select the tactic that solves $\\min\\,({expr})$ over all real $x$, and give the minimum.",
            "Choose the tactic (am_gm / engel / sq_nonneg) for $\\min\\,({expr})$ ($x$ real), then give the minimum.",
            "Route $\\min\\,({expr})$ over real $x$ to a tactic and report the minimum value.",
        ), expr=expr.replace(_UMINUS, "-").replace("²", "^2"))
        t = Trace(q)
        t.given(f"x∈R, target min {expr}")
        t.goal("tactic ∈ {am_gm, engel, sq_nonneg} + min")
        t.route("sq_nonneg")
        t.rw(f"{expr} = (x−{h})²{_pterm(-h * h)}{_pterm(ccoef)} = (x−{h})²{_pterm(r)}")
        t.check(f"f({h}) = {h * h:,}{_pterm(bcoef * h)}{_pterm(ccoef)} = {_um(r)} ✓")
        ans = f"sq_nonneg: {r}"
    t.answer(ans)
    return _problem(question=q, steps=t.build(), answer=ans, stage=stage, problem_type=selected)


# Stages 14.10-14.16 used to emit a constant proof-verdict answer per stage
# ("orbit closed", "unique candidate", ...). That collapsed the 10x-weighted
# answer token to one value for the whole stage -- guessable without reading the
# problem (label collapse / low SNR). The certified object is the candidate
# f(x)=x+value (f(0)=value, recurrence f(x+1)=f(x)+1), so every lane can instead
# COMPUTE a grounded value from it: an image f(q), an inverse preimage, or a
# triple composition. The cert path is unchanged (it only checks the fe_candidate
# leaf's witnesses + that answer_line == problem.answer), but the answer now
# varies with (query, marker), restoring a rich answer distribution.
_FE_COMPUTED_STAGES = frozenset({"14.10", "14.11", "14.12", "14.13", "14.14", "14.15", "14.16"})
_FE_QUERY_POOL = (-3, -2, -1, 1, 2, 3, 4, 5, 6, 8)


def _fmt_add(a: int, b: int) -> str:
    """Render 'a + b' with signed magnitude, e.g. -3 + 2 -> '-3+2', 5 + -4 -> '5-4'."""
    return f"{_fmt(a)}-{abs(b):,}" if b < 0 else f"{_fmt(a)}+{_fmt(b)}"


def _signed(v: int) -> str:
    """Render a signed operand token: 2 -> '+2', -3 -> '-3', 0 -> '+0'."""
    return f"-{abs(v):,}" if v < 0 else f"+{_fmt(v)}"


_FE_PERMS3 = ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))


def _prd(m: int, x: int) -> str:
    """``m·x`` with the operand parenthesized when negative."""
    return f"{_um(m)}·{_fac(x)}"


def _fe_builder(stage: str, title: str, strategy: str, cue: str, selected: str, rng: random.Random) -> Problem:
    """Stages 14.9-14.16, 2026-07-19 grammar rewrite (band A, _fe_expansion).

    The shared f(x)=x+marker liturgy (12-16 lines, 56 lane-constant prose blocks,
    step-token wraparound) is gone. Each stage now has its OWN executable content
    and a computed answer, fitting <=8 lines. ``selected`` is kept as problem_type
    but only samples a stratum (generic / reject) where a reject lane is defined.
    """
    roll = rng.random()
    stratum = "reject" if roll < 0.15 else "generic"
    return {
        "14.9": _fe_9, "14.10": _fe_10, "14.11": _fe_11, "14.12": _fe_12,
        "14.13": _fe_13, "14.14": _fe_14, "14.15": _fe_15, "14.16": _fe_16,
    }[stage](stage, selected, stratum, rng)


def _fe_9(stage, selected, stratum, rng):
    c = rng.randint(2, 9)
    f0 = rng.randint(-9, 9)
    q = rng.choice([v for v in range(-12, 13) if v != 0])
    answer = f0 + c * q
    # The check splits q at x=1 (x=2 when q=1): one target per question. A drawn split
    # point was a hidden choice (2026-11-06); the discarded pick keeps the draw stream.
    rng.choice([v for v in (-3, -2, -1, 1, 2, 3) if v != q and (q - v) != 0])
    a = 1 if q != 1 else 2
    fa = f0 + c * a
    q_ = _question(rng, (
        "$f(x+y)=f(x)+{c}y$ for all reals, and $f(0)={f0}$. Find $f({q})$.",
        "A function satisfies $f(x+y)=f(x)+{c}y$ with $f(0)={f0}$. Compute $f({q})$.",
        "Given $f(x+y)=f(x)+{c}y$ and $f(0)={f0}$, find $f({q})$.",
        "Use the substitution law $f(x+y)=f(x)+{c}y$ with $f(0)={f0}$ to evaluate $f({q})$.",
    ), c=c, f0=_fmt(f0), q=_fmt(q))
    t = Trace(q_)
    t.given(f"f(x+y)=f(x)+{c}y, f(0)={_um(f0)}")
    t.goal(f"f({_um(q)})")
    t.route("substitution")
    t.sub(f"x=0, y={_um(q)} → f(0+{_um(q)}) = f(0)+{_prd(c, q)}")
    t.rw(f"f({_um(q)}) = {_um(f0)}{_pterm(c * q)} = {_um(answer)}")
    t.check(f"x={_um(a)},y={_um(q - a)}: f({_um(a)}) = {_um(f0)}{_pterm(c * a)} = {_um(fa)}; f({_um(q)}) = {_um(fa)}{_pterm(c * (q - a))} = {_um(answer)} ✓")
    t.answer(_um(answer))
    return _problem(question=q_, steps=t.build(), answer=_fmt(answer), stage=stage, problem_type=selected, numeric_answer=float(answer))


def _fe_10(stage, selected, stratum, rng):
    # CANNED, AND BLOCKED -- NOT REPAIRED (2026-08-01, AgentB-poly).
    #
    # 14.10 holds 96 instances: 6 permutations of {0,1,2} x 3 targets x 4
    # phrasings, plus the reject lane. The lemma it teaches (read the range,
    # then pick a preimage) is size-independent, so drawing `size` from 3..6
    # widens it to >5,000 -- and that is what this line did until certification
    # rejected every draw.
    #
    # The blocker is in a file this agent does not own:
    # `certification/oracles/algebra.py:949-953` hardcodes the domain,
    #     table = {int(a): int(v) for a, v in re.findall(r"f\(([0-2])\)=([0-2])", given)}
    #     target = _ints(r"f\(t\)=([0-2])", goal)
    #     if len(table) != 3 or target is None:  ->  fe_expansion_preimage UNKNOWN
    # so any domain other than {0,1,2} fails C2 and
    # `test_stage12_14_olympiad_expansion.py::test_stage14_expansion_answers_
    # computed_and_certified` goes red. Generalising it is three lines --
    # `[0-2]` -> `\d+` in both patterns and `len(table) != 3` -> `not table` --
    # after which `size = rng.randint(3, 6)` here is the whole repair.
    # (While in there: the oracle reports "no preimage" whenever a target has
    # MORE than one preimage, which is wrong for any non-injective map; it is
    # only masked today because the generic lane draws permutations.)
    size = 3
    if stratum == "reject":
        missing = rng.randrange(size)
        others = [v for v in range(size) if v != missing]
        table = {i: others[rng.randrange(len(others))] for i in range(size)}
        target = missing
    else:
        perm = list(range(size))
        rng.shuffle(perm)
        table = {i: perm[i] for i in range(size)}
        target = rng.randrange(size)
    facts = ", ".join(f"f({i})={table[i]}" for i in range(size))
    ran = sorted(set(table.values()))
    ran_set = "{" + ",".join(str(v) for v in ran) + "}"
    dom_tex = "\\{" + ",".join(str(i) for i in range(size)) + "\\}"
    dom_plain = "{" + ",".join(str(i) for i in range(size)) + "}"
    q_ = _question(rng, (
        "$f:{dom}\\to{dom}$ is given by {facts}. Find $t$ with $f(t)={target}$.",
        "For $f:{dom}\\to{dom}$ with {facts}, find $t$ such that $f(t)={target}$.",
        "Given {facts}, determine $t$ with $f(t)={target}$ (or state none exists).",
        "Solve $f(t)={target}$ for the finite map {facts}.",
    ), facts=facts, target=target, dom=dom_tex)
    t = Trace(q_)
    t.given(f"f:{dom_plain}→{dom_plain}, {facts}")
    t.goal(f"t with f(t)={target}")
    t.route("range_before_preimage")
    if target in table.values():
        pre = [i for i in range(size) if table[i] == target][0]
        t.fact("F1", f"ran(f)={ran_set}")
        t.gate(f"{target}∈ran(f) ✓", cites=["F1"])
        t.inv(f"f({pre})={target} → t={pre}")
        t.check(f"f({pre})={target} ✓")
        t.answer(str(pre))
        return _problem(question=q_, steps=t.build(), answer=str(pre), stage=stage, problem_type=selected, numeric_answer=float(pre))
    t.fact("F1", f"ran(f)={ran_set}")
    t.gate(f"{target}∉ran(f) ✗", cites=["F1"])
    t.qed(f"no t with f(t)={target}")
    t.answer("no preimage")
    return _problem(question=q_, steps=t.build(), answer="no preimage", stage=stage, problem_type=selected)


def _fe_11(stage, selected, stratum, rng):
    s = rng.choice([v for v in range(-9, 10) if abs(v) >= 2])
    cst = rng.choice([v for v in range(-9, 10) if abs(v) >= 3])
    q = rng.choice([v for v in range(-9, 10) if v != 0])
    answer = s * q
    q_ = _question(rng, (
        "Which of $f(x)={s}x$, $f(x)={cst}$ satisfies $f(x+y)=f(x)+f(y)$? Evaluate the survivor at ${q}$.",
        "Only one of $f(x)={s}x$, $f(x)={cst}$ is additive. Evaluate that survivor at ${q}$.",
        "Test $f(x)={s}x$ and $f(x)={cst}$ against $f(x+y)=f(x)+f(y)$; evaluate the one that passes at ${q}$.",
    ), s=_fmt(s), cst=_fmt(cst), q=_fmt(q))
    t = Trace(q_)
    t.given(f"f(x+y)=f(x)+f(y); candidates f(x)={_um(s)}x, f(x)={_um(cst)}")
    t.goal(f"survivor at {_um(q)}")
    t.route("test_candidates")
    t.case(f"f={_um(cst)}: f(x+y)={_um(cst)}; f(x)+f(y) = {_um(cst)}+{_um(cst)} = {_um(2 * cst)}; {_um(cst)}≠{_um(2 * cst)} ✗")
    t.case(f"f={_um(s)}x: {_um(s)}(x+y) = {_um(s)}x+{_um(s)}y ✓")
    t.rw(f"survivor f(x)={_um(s)}x → f({_um(q)}) = {_prd(s, q)} = {_um(answer)}")
    t.check(f"f(3+5) = {_um(s)}·8 = {_um(8 * s)} = f(3)+f(5) = {_um(3 * s)}+{_um(5 * s)} ✓")
    t.answer(_um(answer))
    return _problem(question=q_, steps=t.build(), answer=_fmt(answer), stage=stage, problem_type=selected, numeric_answer=float(answer))


def _fe_12(stage, selected, stratum, rng):
    f0 = rng.choice([v for v in range(-9, 10) if v != 0])
    q = rng.choice([v for v in range(-9, 10) if v != 0])
    v1, v2, v3 = q + f0, q + 2 * f0, q + 3 * f0
    q_ = _question(rng, (
        "$f(x+1)=f(x)+1$ and $f(0)={f0}$. Evaluate $f(f(f({q})))$.",
        "Given $f(x+1)=f(x)+1$ with $f(0)={f0}$, compute $f(f(f({q})))$.",
        "Iterate $f$ three times on ${q}$ where $f(x+1)=f(x)+1$ and $f(0)={f0}$.",
    ), f0=_fmt(f0), q=_fmt(q))
    t = Trace(q_)
    t.given(f"f(x+1)=f(x)+1, f(0)={_um(f0)}")
    t.goal(f"f(f(f({_um(q)})))")
    t.route("iterate")
    t.rw(f"f(x) = x+{_um(f0)}" if f0 >= 0 else f"f(x) = x{_um(f0)}")
    t.eval(f"f({_um(q)}) = {_um(q)}{_pterm(f0)} = {_um(v1)}")
    t.eval(f"f({_um(v1)}) = {_um(v1)}{_pterm(f0)} = {_um(v2)}")
    t.eval(f"f({_um(v2)}) = {_um(v2)}{_pterm(f0)} = {_um(v3)}")
    t.check(f"{_um(q)}+3·{_fac(f0)} = {_um(q)}{_pterm(3 * f0)} = {_um(v3)} ✓")
    t.answer(_um(v3))
    return _problem(question=q_, steps=t.build(), answer=_fmt(v3), stage=stage, problem_type=selected, numeric_answer=float(v3))


def _fe_13(stage, selected, stratum, rng):
    a = rng.choice([v for v in range(-9, 10) if abs(v) >= 2])
    if stratum == "reject":
        q = rng.choice((0, -2, -4, -8))
        q_ = _question(rng, (
            "$f:(0,\\infty)\\to R$ satisfies $f(xy)=f(x)+f(y)$ and $f(2)={a}$. Find $f({q})$.",
            "For $f:(0,\\infty)\\to R$ with $f(xy)=f(x)+f(y)$ and $f(2)={a}$, evaluate $f({q})$.",
            "Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)={a}$, find $f({q})$.",
        ), a=_fmt(a), q=_fmt(q))
        t = Trace(q_)
        t.given(f"f:R⁺→R, f(xy)=f(x)+f(y), f(2)={_um(a)}")
        t.goal(f"f({_um(q)})")
        t.route("domain_gate")
        t.gate(f"{_um(q)}>0 ✗")
        t.qed(f"{_um(q)}∉R⁺ → f({_um(q)}) undefined")
        t.answer("undefined")
        return _problem(question=q_, steps=t.build(), answer="undefined", stage=stage, problem_type=selected)
    k = rng.choice((2, 3))
    q = 2 ** k
    answer = k * a
    q_ = _question(rng, (
        "$f:(0,\\infty)\\to R$ satisfies $f(xy)=f(x)+f(y)$ and $f(2)={a}$. Find $f({q})$.",
        "For $f:(0,\\infty)\\to R$ with $f(xy)=f(x)+f(y)$ and $f(2)={a}$, evaluate $f({q})$.",
        "Given $f(xy)=f(x)+f(y)$ on the positive reals and $f(2)={a}$, find $f({q})$.",
    ), a=_fmt(a), q=q)
    t = Trace(q_)
    t.given(f"f:R⁺→R, f(xy)=f(x)+f(y), f(2)={_um(a)}")
    t.goal(f"f({q})")
    t.route("domain_gate")
    t.gate(f"2>0, {q}>0 → legal")
    t.rw(f"f(4) = f(2·2) = f(2)+f(2) = {_um(a)}+{_um(a)} = {_um(2 * a)}")
    if k == 3:
        t.rw(f"f(8) = f(2·4) = f(2)+f(4) = {_um(a)}+{_um(2 * a)} = {_um(3 * a)}")
    t.check(f"f({q}) = {k}·f(2) = {_prd(k, a)} = {_um(answer)} ✓")
    t.answer(_um(answer))
    return _problem(question=q_, steps=t.build(), answer=_fmt(answer), stage=stage, problem_type=selected, numeric_answer=float(answer))


def _fe_14(stage, selected, stratum, rng):
    f0 = rng.choice([v for v in range(-9, 10) if v != 0])
    n = rng.choice((3, 4, 5, 6))
    answer = f0 + n
    vals = [f0 + i for i in range(n + 1)]  # vals[i] = f(i)
    q_ = _question(rng, (
        "$f(x+1)=f(x)+1$ and $f(0)={f0}$. Show each value is forced and find $f({n})$.",
        "Given $f(x+1)=f(x)+1$ with $f(0)={f0}$, force each value and find $f({n})$.",
        "Use the base $f(0)={f0}$ and $f(x+1)=f(x)+1$ to force $f({n})$.",
    ), f0=_fmt(f0), n=n)
    t = Trace(q_)
    t.given(f"f(x+1)=f(x)+1, f(0)={_um(f0)}")
    t.goal(f"f({n})")
    t.route("forcing_chain")
    pieces = [f"f({i}) = {_um(vals[i - 1])}+1 = {_um(vals[i])}" for i in range(1, n + 1)]
    for j in range(0, len(pieces), 2):
        t.rw("; ".join(pieces[j:j + 2]))
    t.qed("each value forced ← base + recurrence")
    t.check(f"f({n}) = {_um(f0)}+{n} = {_um(answer)} ✓")
    t.answer(_um(answer))
    return _problem(question=q_, steps=t.build(), answer=_fmt(answer), stage=stage, problem_type=selected, numeric_answer=float(answer))


def _fe_15(stage, selected, stratum, rng):
    # CANNED-INSTANCE REPAIR 2026-08-01: `start` was 2..24, so 14.15 replayed 23
    # instances behind 3 phrasings (69 total, measured). Nothing about the
    # parity branch needs a small start.
    start = rng.randint(2, 400)

    def step(nv):
        return nv // 2 if nv % 2 == 0 else 3 * nv + 1

    m1 = step(start)
    m2 = step(m1)

    def rule(nv):
        return (f"{nv}/2", "2∣") if nv % 2 == 0 else (f"3·{nv}+1", "2∤")

    r1, p1 = rule(start)
    r2, p2 = rule(m1)
    q_ = _question(rng, (
        "$f:Z\\to Z$ has $f(n)=n/2$ for even $n$ and $f(n)=3n+1$ for odd $n$. Evaluate $f(f({start}))$.",
        "With $f(n)=n/2$ (even $n$) and $f(n)=3n+1$ (odd $n$), compute $f(f({start}))$.",
        "For the piecewise $f(n)=n/2$ or $3n+1$ by parity, evaluate $f(f({start}))$.",
    ), start=start)
    t = Trace(q_)
    t.given("f:Z→Z, f(n)=n/2 (2∣n), f(n)=3n+1 (2∤n)")
    t.goal(f"f(f({start}))")
    t.route("branch_by_parity")
    t.case(f"{p1}{start} → f({start}) = {r1} = {m1}")
    t.case(f"{p2}{m1} → f({m1}) = {r2} = {m2}")
    t.check(f"{p1}{start} ✓, {p2}{m1} ✓")
    t.answer(str(m2))
    return _problem(question=q_, steps=t.build(), answer=str(m2), stage=stage, problem_type=selected, numeric_answer=float(m2))


def _fe_16(stage, selected, stratum, rng):
    if rng.random() < 0.5:
        c = rng.choice([v for v in range(-9, 10) if v != 0])
        n = rng.choice((2, 3, 4, 5, 6))
        val = n * c
        q_ = _question(rng, (
            "$f(a+b)=f(a)+f(b)$ on $Z$ with $f(1)={c}$. Pick the first legal move in $\\{{sub\\_zero, iterate\\_base, inverse\\}}$ and find $f({n})$.",
            "Route $f(a+b)=f(a)+f(b)$ ($f(1)={c}$) to a move in $\\{{sub\\_zero, iterate\\_base, inverse\\}}$ and evaluate $f({n})$.",
            "For $f(a+b)=f(a)+f(b)$ with $f(1)={c}$, choose the move and compute $f({n})$.",
        ), c=_fmt(c), n=n)
        t = Trace(q_)
        t.given(f"f(a+b)=f(a)+f(b), f(1)={_um(c)}")
        t.goal(f"first move ∈ {{sub_zero, iterate_base, inverse}} + f({n})")
        t.route("iterate_base")
        t.rw(f"f({n}) = {n}·f(1) = {_prd(n, c)} = {_um(val)}")
        t.check(f"f(2) = {_um(c)}+{_um(c)} = {_um(2 * c)}; f({n}) = f({n - 1})+f(1) → {_um(val)} ✓")
        ans = f"iterate_base: {val}"
        t.answer(ans)
        return _problem(question=q_, steps=t.build(), answer=ans, stage=stage, problem_type=selected)
    perm = rng.choice(_FE_PERMS3)
    table = {i: perm[i] for i in range(3)}
    x = rng.choice((0, 1, 2))
    val = table[x]
    facts = ", ".join(f"f({i})={table[i]}" for i in range(3))
    q_ = _question(rng, (
        "For the finite table {facts}, pick the first legal move in $\\{{table\\_lookup, iterate\\_base, inverse\\}}$ and find $f({x})$.",
        "Route the finite map {facts} to a move in $\\{{table\\_lookup, iterate\\_base, inverse\\}}$ and evaluate $f({x})$.",
        "Given {facts}, choose the move and compute $f({x})$.",
    ), facts=facts, x=x)
    t = Trace(q_)
    t.given(f"domain={{0,1,2}}, {facts}")
    t.goal(f"first move ∈ {{table_lookup, iterate_base, inverse}} + f({x})")
    t.route("table_lookup")
    t.rw(f"f({x}) = {val}")
    t.check(f"f({x})={val} ∈ {{0,1,2}} ✓")
    ans = f"table_lookup: {val}"
    t.answer(ans)
    return _problem(question=q_, steps=t.build(), answer=ans, stage=stage, problem_type=selected)


_STAGE22_PROBLEM_TYPES = ("core", "edge", "domain", "equality", "reject", "assembly")


_STAGE22_GAP = frozenset({"22.1", "22.2", "22.3", "22.4", "22.5", "22.10", "22.11"})
_STAGE22_AFFINE = frozenset({"22.6", "22.7", "22.9"})


def _stage22_leaf(stage: str, lane: str, a: int, b: int) -> tuple[tuple[ReasoningStep, ...], str]:
    """Return (oracle-bound leaf steps, computed answer) for one stage-22 lane.

    2026-07-19 band-B family-22 rewrite. Every leaf binds to a REAL certification
    oracle (the four phantom targets algebra_homogenized_gap / fe_domain_
    substitution / fe_existence_uniqueness / branch_repair_mod3 are gone,
    rebound to algebra_inequality_gap / algebra_affine_value / branch_exhaustive
    per the doc §6 default). The answer is the value the oracle recomputes, so
    the 10x-weighted answer channel carries the leaf content, not a status string.
    Leaves are plain (no lemma:/depends_on:/assemble: framing) so the trace is a
    single honest C2 leaf, not a spurious C3 assembly (honest-C3 gate ruling).
    """
    if stage in _STAGE22_GAP:
        gap = (a - b) * (a - b)
        equality = "a=b" if a == b else "a!=b"
        if stage == "22.11" or lane == "reject":
            # invalid-theorem-shortcut rejection, repaired by the checked square gap
            steps = (
                _step("route: reject_then_repair", "route"),
                _step("reject: theorem_shortcut ⊥ (missing precondition: positivity/convexity)", "reject"),
                _step(f"gate: (a−b)²=gap={gap:,}", "gate"),
                _step("verified_by: L1 <- theorem_precondition_rejection", "verified_by"),
                _step(f"check: (a−b)² = ({a:,}−{b:,})² = {gap:,}", "check"),
            )
            return steps, f"{gap:,}"
        if lane == "equality":
            witness = "attained" if a == b else "rejected"
            steps = (
                _step("route: equality_audit", "route"),
                _step(f"eval: (a−b)² = ({a:,}−{b:,})² = {gap:,}", "eval"),
                _step(f"prove_leaf: L1 equality_gap_audit value={gap:,} witness={witness}", "prove_leaf"),
                _step("verified_by: L1 <- equality_attainment_audit", "verified_by"),
                _step(f"check: gap = {gap:,}; equality {witness}", "check"),
            )
            return steps, f"{gap:,}"
        steps = (
            _step("route: inequality_gap", "route"),
            _step("rw: a²+b²−2ab = (a−b)²", "rw"),
            _step(f"eval: (a−b)² = ({a:,}−{b:,})² = {gap:,}", "eval"),
            _step(f"prove_leaf: L1 inequality_gap value=(a-b)^2={gap:,} equality={equality}", "prove_leaf"),
            _step("verified_by: L1 <- algebra_inequality_gap", "verified_by"),
            _step(f"check: {a:,}²+{b:,}²−2·{a:,}·{b:,} = {gap:,}", "check"),
        )
        return steps, f"{gap:,}"

    if stage in _STAGE22_AFFINE:
        slope = a or 1
        intercept = b
        target = a + b
        value = slope * target + intercept
        if lane == "reject":
            # arbitrary-constant candidate rejected against the checked affine value
            steps = (
                _step("route: candidate_rejection", "route"),
                _step("reject: f≡c ⊥ violates target-value", "reject"),
                _step(f"gate: f({target:,})={value:,}", "gate"),
                _step("verified_by: L1 <- fe_candidate_rejection", "verified_by"),
                _step(f"check: f({target:,}) = {slope:,}·{target:,}{_pterm(intercept)} = {value:,}", "check"),
            )
            return steps, f"{value:,}"
        steps = (
            _step("route: affine_value", "route"),
            _step(f"sub: x={target:,} → f({target:,}) = {slope:,}·{target:,}{_pterm(intercept)}", "sub"),
            _step(f"eval: {slope * target:,}{_pterm(intercept)} = {value:,}", "eval"),
            _step(f"prove_leaf: L1 affine_value f(x)={slope:,}x{_pterm(intercept)} target={target:,} value={value:,}", "prove_leaf"),
            _step("verified_by: L1 <- algebra_affine_value", "verified_by"),
            _step(f"check: f({target:,}) = {value:,}", "check"),
        )
        return steps, f"{value:,}"

    if stage == "22.8":
        start = a % 3
        iterations = 3 + (b % 3)
        table = {0: 1, 1: 2, 2: 0}
        value = start
        for _ in range(iterations):
            value = table[value]
        steps = (
            _step("route: finite_table_orbit", "route"),
            _step("domain: finite_table f(0)=1, f(1)=2, f(2)=0", "domain"),
            _step(f"eval: iterate f from {start} for {iterations} steps → {value}", "eval"),
            _step(f"prove_leaf: L1 finite_table target=f^{iterations}({start}) value={value}", "prove_leaf"),
            _step("verified_by: L1 <- algebra_finite_table", "verified_by"),
            _step(f"check: f^{iterations}({start}) = {value}", "check"),
        )
        return steps, str(value)

    if stage == "22.12":
        # residue exhaustion: which classes mod m make (k²+t) ≡ 0 (mod m)?
        modulus = 2 + (a % 3)  # 2, 3, or 4
        t = 1 + (b % modulus)
        residues = tuple(range(modulus))
        residue_set = "{" + ",".join(str(r) for r in residues) + "}"
        qualifying = [r for r in residues if (r * r + t) % modulus == 0]
        answer = "{" + ",".join(str(r) for r in qualifying) + "}"
        steps = (
            _step("route: branch_exhaustive", "route"),
            _step(f"case: k mod {modulus} → residues {residue_set}", "case"),
            _step(f"eval: {{ (r²+{t}) mod {modulus} : r∈{residue_set} }} → zeros at {answer}", "eval"),
            _step(f"branch_exhaustive: modulus={modulus} residues={residue_set}", "branch_exhaustive"),
            _step(f"prove_leaf: L1 branch_coverage modulus={modulus} residues={residue_set}", "prove_leaf"),
            _step(f"verified_by: L1 <- branch_exhaustive:modulus={modulus},residues={residue_set}", "verified_by"),
            _step(f"check: {modulus} residue classes exhaust ℤ mod {modulus}", "check"),
        )
        return steps, answer

    raise ValueError(stage)


_STAGE22_QUESTIONS = {
    "22.1": "Homogenize $a^2+b^2\\ge s^2/2$ ($s=a+b$) for $a={a}$, $b={b}$ and report the square gap.",
    "22.2": "Normalize $a={a}$, $b={b}$ to $p=a+b$, $q=ab$ and report the reduced gap $(a-b)^2$.",
    "22.3": "Tangent-line trick at the vertex for $a={a}$, $b={b}$: report the convex gap $(a-b)^2$.",
    "22.4": "Write the SOS gap for $a={a}$, $b={b}$ as a nonnegative square and evaluate it.",
    "22.5": "Audit equality in $a^2+b^2\\ge 2ab$ for $a={a}$, $b={b}$: report the gap and its witness.",
    "22.6": "$f$ additive with the sampled slope; for $a={a}$, $b={b}$ evaluate the candidate at $a+b$.",
    "22.7": "Domain-specific recurrence FE with parameters $a={a}$, $b={b}$: evaluate at $a+b$.",
    "22.9": "Classify the affine parameters $a={a}$, $b={b}$ and evaluate the fixed candidate at $a+b$.",
    "22.8": "Iterate the finite map $f:\\{{0,1,2\\}}$ ($0\\mapsto1,1\\mapsto2,2\\mapsto0$) from $a={a}$ for $3+(b\\bmod 3)$ steps ($b={b}$).",
    "22.10": "$f$ from the additive family with $a={a}$, $b={b}$: report the inequality gap it feeds.",
    "22.11": "Reject the invalid theorem shortcut for $a={a}$, $b={b}$, repair it, and report the checked gap.",
    "22.12": "For which residues of $k$ does $k^2+t$ vanish mod $m$ (from $a={a}$, $b={b}$)? Exhaust the cases.",
}

# The reject and equality lanes print a different trace (route reject_then_repair /
# candidate_rejection / equality_audit) from the same instance, so the question names
# the lane (2026-11-06: one question, one target). 22.11 is the reject lane by design.
# 22.5 asks for an equality audit on every lane, yet only the equality lane prints the
# equality_audit route, so it carries the cue as well.
_STAGE22_LANE_CUES = {
    ("gap", "reject"): " First reject the theorem shortcut that lacks its precondition, then repair it.",
    ("gap", "equality"): " Audit whether equality is attained.",
    ("affine", "reject"): " First reject a constant candidate f≡c against the target value.",
}


def _stage22_lane_cue(stage: str, lane: str) -> str:
    if stage == "22.11":
        return ""
    family = "gap" if stage in _STAGE22_GAP else ("affine" if stage in _STAGE22_AFFINE else "")
    return _STAGE22_LANE_CUES.get((family, lane), "")


_STAGE22_QUESTION_FRAMES = (
    "{q}",
    "{title}. {q}",
    "Proof-leaf task ({title}): {q}",
    "{q} (checked leaf)",
)


def _stage22_builder(stage: str, title: str, strategy: str, cue: str, selected: str, rng: random.Random) -> Problem:
    edge = selected == "edge"
    equality = selected == "equality"
    # CANNED-INSTANCE REPAIR 2026-08-01: the non-edge lanes drew `a` from
    # (1,2,3,4,5) and `b` from (2,3,5,7), which is 22 distinct (a, b) surfaces
    # for the whole band -- 22.11 measured 88 questions (22 x 4 frames) and the
    # other eleven stages 177-195. The `edge` lane keeps its rollover pool
    # verbatim (that lane exists to hit the digit boundaries); the ordinary lanes
    # now draw. `a = 0` stays excluded everywhere: the affine leaves read
    # `slope = a or 1`, so a shown `a=0` would silently mean slope 1.
    a = rng.choice((1, 9, 10, 99, 100)) if edge else rng.randint(1, 99)
    b = a if equality else (rng.choice((1, 2, 10, 100, 1_000)) if edge else rng.randint(1, 99))
    if equality and stage in _STAGE22_GAP and stage != "22.11" and rng.random() < 0.5:
        # The equality lane of a gap stage is named in its question ("Audit whether equality
        # is attained."), so with b=a on every draw that question decided the answer 0
        # (lint L53, 2026-11-07). Half its draws now have b != a: the audit's outcome
        # (attained with gap 0, or rejected with the gap) is computed, not given.
        b = rng.randint(1, 98)
        b += b >= a

    leaf_steps, answer = _stage22_leaf(stage, selected, a, b)
    numeric = float(answer.replace(",", "")) if answer.lstrip("-").replace(",", "").isdigit() else None

    # A single honest leaf: given -> goal -> route/leaf -> answer. No assemble:/
    # lemma:/depends_on: framing (that would trigger the C3 proof-assembly
    # requirement the honest-C3 gate cannot grant a single-leaf trace).
    steps = (
        _step(f"given: a={a:,}, b={b:,}, domain=nonnegative", "given"),
        _step(f"goal: {cue}", "goal"),
        *leaf_steps,
        _step(f"answer: {answer}", "answer"),
    )
    question = _question(
        rng,
        _STAGE22_QUESTION_FRAMES,
        q=_STAGE22_QUESTIONS[stage].format(a=_fmt(a), b=_fmt(b)) + _stage22_lane_cue(stage, selected),
        title=title,
    )
    return _problem(question=question, steps=steps, answer=answer, stage=stage, problem_type=selected, numeric_answer=numeric)



def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_AlgebraExpansionBase,),
        {
            "_spec": spec,
            "__module__": __name__,
            "__doc__": f"Generator for substage {spec.stage}.",
        },
    )
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


_STAGE12 = (
    ("12.9", "coefficient_comparison_12_9", "CoefficientComparisonGenerator", "Coefficient Comparison", "identity_construction", "coefficient_ledger", "expand/equate"),
    ("12.10", "polynomial_remainder_chain_12_10", "PolynomialRemainderChainGenerator", "Polynomial Remainder Chains", "polynomial_root_constraints", "linear_divisor_remainder", "remainder theorem"),
    ("12.11", "root_taxonomy_degeneracy_12_11", "RootTaxonomyDegeneracyGenerator", "Root Taxonomy", "polynomial_root_constraints", "leading_coefficient_or_discriminant", "root taxonomy"),
    ("12.12", "complex_root_structure_12_12", "ComplexRootStructureGenerator", "Complex Root Structure", "symmetric_expression", "conjugate_pair", "conjugate roots"),
    ("12.13", "recurrence_algebra_12_13", "RecurrenceAlgebraGenerator", "Recurrence Algebra", "substitution_choice", "closed_form_state", "recurrence"),
    ("12.14", "parameter_loci_12_14", "ParameterLociGenerator", "Parameter Loci", "parameter_cases", "parameter_forces_branch", "parameter locus"),
    ("12.15", "algebraic_invariants_12_15", "AlgebraicInvariantsGenerator", "Algebraic Invariants", "invariant_strategy", "preserved_residue", "invariant"),
    ("12.16", "multi_lemma_algebra_chain_12_16", "MultiLemmaAlgebraChainGenerator", "Multi-Lemma Algebra Chain", "vieta_transform", "symmetric_target", "two algebra leaves"),
)

_STAGE13 = (
    ("13.9", "weighted_am_gm_13_9", "WeightedAmGmGenerator", "Weighted AM-GM", "am_gm_direct", "weighted_positive_terms"),
    ("13.10", "holder_generalized_cauchy_13_10", "HolderGeneralizedCauchyGenerator", "Holder / Generalized Cauchy", "cauchy_engel", "positive_denominator_sum"),
    ("13.11", "jensen_tangent_bounds_13_11", "JensenTangentBoundsGenerator", "Jensen / Tangent Bounds", "monotonic_bound", "convex_interval_contact"),
    ("13.12", "schur_uvw_lite_13_12", "SchurUvwLiteGenerator", "Schur and uvw-lite", "symmetric_reduction", "symmetric_degree_three"),
    ("13.13", "sos_decomposition_13_13", "SosDecompositionGenerator", "SOS Decomposition", "identity_construction", "nonnegative_square_terms"),
    ("13.14", "homogenization_13_14", "HomogenizationGenerator", "Homogenization", "symmetric_reduction", "scale_normalization"),
    ("13.15", "boundary_equality_audit_13_15", "BoundaryEqualityAuditGenerator", "Boundary and Equality Audit", "equality_case_tracking", "attainment_vs_boundary"),
    ("13.16", "inequality_family_recognition_13_16", "InequalityFamilyRecognitionGenerator", "Inequality Family Recognition", "theorem_recognition_mixed", "valid_family_with_distractor"),
)

_STAGE14 = (
    ("14.9", "substitution_dependency_graph_14_9", "SubstitutionDependencyGraphGenerator", "Substitution Dependency Graph", "compare_substitutions", "dependency_between_P_nodes"),
    ("14.10", "surjective_preimage_picking_14_10", "SurjectivePreimagePickingGenerator", "Surjective Preimage Picking", "injective_surjective", "range_fact_before_preimage"),
    ("14.11", "constant_zero_identity_degeneracy_14_11", "ConstantZeroIdentityDegeneracyGenerator", "Constant / Zero / Identity Degeneracy", "parity_additivity", "degenerate_solution_first"),
    ("14.12", "composition_iteration_14_12", "CompositionIterationGenerator", "Composition and Iteration", "finite_domain_table", "orbit_or_fixed_point"),
    ("14.13", "domain_specific_fe_14_13", "DomainSpecificFeGenerator", "Domain-Specific FE", "constrained_cauchy", "domain_controls_transform"),
    ("14.14", "existence_uniqueness_fe_14_14", "ExistenceUniquenessFeGenerator", "Existence plus Uniqueness", "prove_uniqueness", "candidate_then_verify"),
    ("14.15", "multi_branch_fe_parameters_14_15", "MultiBranchFeParametersGenerator", "Multi-Branch FE Parameters", "branch_constraints", "parameter_case_exhaustion"),
    ("14.16", "fe_recognition_distractors_14_16", "FeRecognitionDistractorsGenerator", "FE Recognition with Distractors", "theorem_recognition_mixed", "first_substitution_rejects_bad_range"),
)

_STAGE22 = (
    ("22.1", "homogenize_then_inequality_22_1", "HomogenizeThenInequalityGenerator", "Homogenize then Inequality", "proof_assembly", "scale_before_bound"),
    ("22.2", "normalize_uvw_symmetric_22_2", "NormalizeUvwSymmetricGenerator", "Normalize then uvw", "proof_assembly", "normalization_before_reduction"),
    ("22.3", "jensen_tangent_proof_22_3", "JensenTangentProofGenerator", "Jensen/Tangent Proof", "proof_assembly", "domain_ledger_for_convexity"),
    ("22.4", "sos_proof_assembly_22_4", "SosProofAssemblyGenerator", "SOS Proof Assembly", "proof_assembly", "expansion_then_nonnegative_leaf"),
    ("22.5", "equality_case_prove_reject_22_5", "EqualityCaseProveRejectGenerator", "Equality Case Prove or Reject", "proof_assembly", "attainment_audit"),
    ("22.6", "fe_existence_uniqueness_proof_22_6", "FeExistenceUniquenessProofGenerator", "FE Existence + Uniqueness", "proof_assembly", "candidate_and_uniqueness"),
    ("22.7", "fe_domain_specific_proof_22_7", "FeDomainSpecificProofGenerator", "FE Domain-Specific Proof", "proof_assembly", "domain_specific_operations"),
    ("22.8", "fe_composition_orbit_proof_22_8", "FeCompositionOrbitProofGenerator", "FE Composition / Orbit Proof", "proof_assembly", "orbit_dependency"),
    ("22.9", "fe_parameter_classification_22_9", "FeParameterClassificationGenerator", "FE Parameter Classification", "proof_assembly", "parameter_branches"),
    ("22.10", "inequality_fe_mixed_bound_22_10", "InequalityFeMixedBoundGenerator", "Inequality + FE Mixed Bound", "proof_assembly", "function_constraint_to_bound"),
    ("22.11", "invalid_theorem_distractor_rejection_22_11", "InvalidTheoremDistractorRejectionGenerator", "Invalid Theorem Distractor Rejection", "proof_assembly", "missing_precondition_named"),
    ("22.12", "multi_branch_proof_assembly_22_12", "MultiBranchProofAssemblyGenerator", "Multi-Branch Proof Assembly", "proof_assembly", "branch_exhaustive_then_assemble"),
)

for stage, registry, class_name, title, strategy, cue, operation in _STAGE12:
    _register(_Spec(stage, registry, class_name, _STAGE12_EXPANSION_TYPES, lambda selected, rng, stage=stage, title=title, strategy=strategy, cue=cue, operation=operation: _algebra_builder(stage, title, strategy, cue, operation, selected, rng)))

for stage, registry, class_name, title, strategy, cue in _STAGE13:
    _register(_Spec(stage, registry, class_name, ("core", "edge", "denominator", "equality", "boundary", "zero_scale", "distractor"), lambda selected, rng, stage=stage, title=title, strategy=strategy, cue=cue: _ineq_builder(stage, title, strategy, cue, selected, rng)))

for stage, registry, class_name, title, strategy, cue in _STAGE14:
    _register(_Spec(stage, registry, class_name, _STAGE14_FE_TYPES, lambda selected, rng, stage=stage, title=title, strategy=strategy, cue=cue: _fe_builder(stage, title, strategy, cue, selected, rng)))

def _stage22_problem_types(stage: str) -> tuple[str, ...]:
    # 22.11's leaf-line dispatch forces reject-lane content for any selected
    # case other than "domain"/"equality"/"reject" (see _stage22_leaf_lines:
    # `if selected == "reject" or stage == "22.11": return (...)` fires before
    # the "assembly"/default branches). Exposing "core"/"edge"/"assembly" as
    # reachable problem_types for 22.11 would label the trace with a case that
    # never actually runs -- restrict to the lanes it genuinely implements.
    if stage == "22.11":
        return ("domain", "equality", "reject")
    return _STAGE22_PROBLEM_TYPES


for stage, registry, class_name, title, strategy, cue in _STAGE22:
    _register(_Spec(stage, registry, class_name, _stage22_problem_types(stage), lambda selected, rng, stage=stage, title=title, strategy=strategy, cue=cue: _stage22_builder(stage, title, strategy, cue, selected, rng)))
