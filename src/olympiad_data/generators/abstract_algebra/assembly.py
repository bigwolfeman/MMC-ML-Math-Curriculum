"""Stage 40 abstract-algebra theorem execution (teens-band grammar).

FULL REPLACEMENT (2026-07-19, band_C/F38-40-abstract-algebra.md). The old
stage-40 answered the constant string ``proof assembled`` for all 12 substages
from a keyword-salad liturgy. Every lane now EXECUTES its theorem on sampled
data and answers the computed object:

- 40.1-40.9 execute finite group/ring theorems (subgroup, order, kernel/image,
  homomorphism, quotient, orbit-stabilizer, ideal, quotient-ring). These reuse
  the stage-38/39 builders (DRY) — the content genuinely duplicates 38/39, per
  the band diagnosis; the surviving unique value of stage 40 is below.
- 40.7 class equation EXECUTED (S_3: 6=1+3+2; abelian Z_n: n=n·1).
- 40.10 CRT solve (new content).
- 40.11 refute or certify the claim that Z_n is a field (new content; since 2026-11-06 the answer is the verdict
  and the ring is a field on half the draws).
- 40.12 GENUINE 2-leaf citation assembly (kernel-is-subgroup + kernel-is-ideal).
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import dataclass
from functools import partial
from math import gcd
from typing import Callable, Optional

import olympiad_data.generators.trace_ops_assembly  # noqa: F401
from olympiad_data.core.types import Domain
from olympiad_data.generators.abstract_algebra.groups import (
    _b_hom,
    _b_kernel_image,
    _b_order_enum,
    _b_orbit_stab,
    _b_quotient_order,
    _b_subgroup,
    _set,
)
from olympiad_data.generators.abstract_algebra.rings import (
    _FIELD_PRIMES,
    _b_ideal,
    _b_quotient_ring,
    _draw_composite_n,
    _is_prime,
)
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.generators.trace_ops_assembly import append_two_leaf

__all__: list[str] = []

_EDGE_WEIGHT = 0.15


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _spin(q_core, surface, title, lane, rng):
    """Compose the visible question from a DATA-FREE ``q_core`` plus ``surface``.

    2026-08-01 (D-2, assembly remainder). Every variant below is ``q_core``
    followed by ``surface``, so any instance value a builder puts in BOTH halves
    is printed twice in the visible question. ``groups._spin`` and
    ``rings._spin`` were repaired first; this file is the same shape and was the
    open remainder. Measured here over 400 draws x 12 stages with the real
    augmented tokenizer, longest repeated token block per question:

        band mean  4.4 of 38.0 question tokens (11.5%)  ->  2.3 of 35.4 (6.4%)
        40.10 CRT  17.1 of 61.1 (27.9%)                 ->   3.7 of 50.1 (7.5%)
        40.12       9.2 of 63.2 (14.5%)                 ->   1.1 of 44.7 (2.5%)
        40.11       3.8 of 24.6 (15.5%)                 ->   1.1 of 23.8 (4.6%)
        40.7        3.2 of 29.0 (11.0%)                 ->   2.2 of 27.6 (7.9%)

    The band mean is dragged by 40.3/40.4/40.6, whose builders are IMPORTED from
    ``groups.py``; nothing in this file controls them. Over the four builders
    defined here the block fell 8.3 -> 2.0 tokens.

    Question tokens compete with the derivation for the hard 512 ceiling, and
    truncation is right-side, so an overrun costs the ``<|A|>`` block -- the very
    tokens carrying the 10-15x answer weight -- before it costs anything else.

    The contract is therefore: **``q_core`` states the TASK, ``surface`` states
    the INSTANCE.** No builder in this file may interpolate ``n``, a modulus, a
    residue, a map formula or a group name into ``q_core``; ``surface`` is the
    single source of those, and it is always present in the composed question,
    so nothing the derivation needs is lost.

    The residual is intrinsic to the payloads, not a ``_spin`` defect: 40.7's
    ``Z_n, |Z_n|=n`` names the group twice by construction, and 40.10's two
    congruences necessarily repeat ``x≡`` and ``(mod``. Both survive a
    ``q_core``-vs-``surface`` disjointness check, which is what the gate asserts.

    Pinned by ``tests/generators/test_assembly_40_question_dedup.py``.
    """
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Execute the theorem. {q_core} Setup: {surface}.",
        f"{q_core} Here {surface}.",
        f"Compute exactly. {q_core} Values: {surface}.",
        f"Task ({subject}): {q_core} Data: {surface}.",
        f"{q_core} Use the stated data: {surface}.",
        f"Finite-model task. {q_core} Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [f"Edge case — {q_core} Check: {surface}.", f"Boundary {subject}: {q_core} Data: {surface}."]
    return rng.choice(variants)


# --------------------------------------------------------------------------
# new stage-40 builders
# --------------------------------------------------------------------------
def _b_class_equation(lane, rng):  # 40.7
    if rng.random() < 0.4:
        group = "S3"
        ans = "6=1+3+2"
        surface = "S_3, |S_3|=6"
        data = {"family": "class_equation", "group": "S3"}

        def steps(qs):
            t = Trace(qs).given("S_3, |S_3|=6").goal("class equation").route("class_equation")
            t.eval("class(id)=1")
            t.eval("class(transpositions)=3, class(3-cycles)=2")
            t.use("class_eq", "6=1+3+2")
            t.check("1+3+2=6 ✓")
            return t.answer(ans).build()

        # q_core is DATA-FREE (D-2): `surface` names S_3 and its order, and the
        # composed question always carries `surface`, so the branch the trace
        # takes is still fully disclosed.
        return "Write the class equation of the stated group.", surface, ans, data, steps

    n = rng.randint(3, 12)
    ans = f"{n}={n}·1"
    surface = f"Z_{n}, |Z_{n}|={n}"
    data = {"family": "class_equation", "group": n}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, |Z_{n}|={n}").goal("class equation").route("class_equation")
        t.eval("abelian → |class(x)|=1 ∀x")
        t.use("class_eq", f"{n}={n}·1")
        t.check(f"{n}·1={n} ✓")
        return t.answer(ans).build()

    # Naming the group ABELIAN is method disclosure, not data: it is what fixes
    # the one-eval trace shape against S_3's two-eval shape. `Z_n` and `n` stay
    # in `surface` only.
    return "Write the class equation of the stated abelian group.", surface, ans, data, steps


def _b_crt(lane, rng):  # 40.10
    pairs = [(3, 5), (2, 5), (3, 4), (2, 7), (3, 7), (4, 5), (2, 9), (5, 6), (3, 8), (5, 7), (2, 11), (4, 7)]
    m1, m2 = rng.choice(pairs)
    a, b = rng.randrange(m1), rng.randrange(m2)
    M = m1 * m2
    sol = next(x for x in range(M) if x % m1 == a and x % m2 == b)
    residues = [x for x in range(M) if x % m1 == a]
    ans = str(sol)
    surface = f"x≡{a} (mod {m1}), x≡{b} (mod {m2}), 0≤x<{M}"
    data = {"family": "crt", "a": a, "m1": m1, "b": b, "m2": m2}

    def steps(qs):
        t = Trace(qs).given(f"x≡{a} mod {m1}, x≡{b} mod {m2}, 0≤x<{M}").goal("x").route("crt")
        t.gate(f"gcd({m1},{m2})=1 ✓")
        t.eval(f"x≡{a} mod {m1} → x∈{{{','.join(str(r) for r in residues)}}}")
        t.inv(f"x≡{b} mod {m2} → x={sol}")
        t.check(f"{sol} mod {m1}={a} ✓, {sol} mod {m2}={b} ✓")
        return t.answer(ans).build()

    # D-2, worst case in the band: the old q_core restated the whole congruence
    # system that `surface` already carries, 17.1 of 61.1 question tokens (27.9%)
    # printed twice. `surface` keeps both congruences AND the range bound, so the
    # composed question still states every literal the derivation consumes.
    return "Solve the simultaneous congruence system for the unique residue in the stated range.", surface, ans, data, steps


def _b_field_refutation(lane, rng):  # 40.11
    # Canonical witness = the SMALLEST non-unit >=2, the 39.6 rule (rings.py). It is
    # a trace line only: the procedure fixes it, the answer does not carry it.
    #
    # 2026-11-06 (maintainer ruling 4, W-GFIX39). The old question said "Show that the
    # stated ring is not a field" on 400/400 draws, so the verdict half of the
    # answer was the question's own words, and the answer `not_field:witness=k`
    # added k by a rule the question does not state (382/400 draws have a second
    # non-unit). Verdict-only on that question would be one constant label. So the
    # question now asks to refute OR certify the claim, the ring is a field on one
    # half of the draws, and the answer is the verdict the trace reaches. n is drawn
    # first from the old composite pool (``_draw_composite_n``, so a composite draw
    # keeps the n it had), then replaced by a prime on half the draws; drawing in
    # this order keeps 40.11 from mirroring 39.6's n at the same seed.
    n = _draw_composite_n(rng)
    if rng.random() < 0.5:
        n = rng.choice(_FIELD_PRIMES)
    is_field = _is_prime(n)
    ans = "field" if is_field else "not_field"
    surface = f"Z_{n}, claim=field"
    data = {"family": "field_refutation", "n": n}
    if not is_field:
        data["witness"] = next(j for j in range(2, n) if gcd(j, n) != 1)

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, claim=field").goal("refute or certify").route("refute")
        if is_field:
            t.use("prime", f"{n} prime → every nonzero is a unit")
            t.check(f"|units|={n}−1={n - 1} ✓")
        else:
            k = data["witness"]
            g = gcd(k, n)
            kp = n // g
            t.wit(f"gcd({k},{n})={g}≠1 → {k} has no inverse")
            multiples = _set((k * j) % n for j in range(n))
            t.eval(f"{k}·j mod {n}∈{multiples} ∌1")
            t.check(f"{k}·{kp}={k * kp}≡0 mod {n} ✓")
        return t.answer(ans).build()

    # D-2: `surface` is `Z_n, claim=field`; q_core names no instance value.
    return "Refute or certify the claim that the stated ring is a field.", surface, ans, data, steps


def _b_mixed_assembly(lane, rng):  # 40.12 genuine 2-leaf
    n = rng.randint(6, 12)
    d = rng.choice([d for d in range(2, n) if n % d == 0] or [1])
    ker = sorted({x for x in range(n) if x % d == 0})
    ans = f"kernel={_set(ker)}"
    surface = f"Z_{n}, f(x)=x mod {d}"
    data = {"family": "mixed_assembly", "n": n, "d": d,
            "l1": "L_sg", "c1": "mix_subgroup", "l2": "L_id", "c2": "mix_ideal"}

    def steps(qs):
        t = Trace(qs, max_lines=11).given(f"Z_{n}, f(x)=x mod {d}").goal("ker structure").route("assembly")
        return append_two_leaf(
            t,
            "L_sg", f"ker={_set(ker)}: a+b∈ker ✓",
            "L_id", f"r·ker⊆ker ✓",
            "mix_subgroup", "mix_ideal",
            ans,
        )

    # D-2: the old q_core spelled the map out in full and `surface` repeated it,
    # 9.2 of 63.2 question tokens. Dropping the codomain loses no information --
    # `f(x)=x mod d` on `Z_n` determines Z_d -- and ker(f) is computed from n and
    # d alone, both of which `surface` states.
    return "For the stated ring map f, assemble that its kernel is both a subgroup and an ideal, and give ker(f).", surface, ans, data, steps


# --------------------------------------------------------------------------
# spec table + registration
# --------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    problem_type: str
    builder: Callable


class _Stage40Base(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, "edge"]

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0,
                 *, max_digits=None, min_digits=None, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is None:
            lane = "edge" if rng.random() < _EDGE_WEIGHT else "standard"
        elif problem_type in ("edge",):
            lane = "edge"
        elif problem_type == self._spec.problem_type:
            lane = "standard"
        else:
            raise ValueError(f"unsupported problem_type {problem_type!r}; expected {self.problem_types!r}")
        q_core, surface, answer, data, steps_fn = self._spec.builder(lane, rng)
        question = _spin(q_core, surface, self._spec.title, lane, rng)
        steps = steps_fn(question)
        payload = _payload({**data, "answer": answer, "stage": self._spec.stage})
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self._spec.stage,
            domain=Domain.ALGEBRA,
            problem_type=self._spec.problem_type if lane != "edge" else f"{self._spec.problem_type}_edge",
            difficulty=difficulty,
            symbolic_answer=answer,
            cert_payload=payload,
        )


_BUILDERS = {
    1: partial(_b_subgroup, verdict_only=True, positive_at=0.5),  # subgroup test (verdict only, ruling 4)
    2: _b_order_enum,      # element order
    3: _b_kernel_image,    # kernel/image
    4: partial(_b_hom, verdict_only=True, positive_at=0.5),       # homomorphism (verdict only, ruling 4)
    5: _b_quotient_order,  # quotient order
    6: _b_orbit_stab,      # orbit-stabilizer
    7: _b_class_equation,  # class equation (executed)
    8: _b_ideal,           # ideal test
    9: _b_quotient_ring,   # quotient ring order
    10: _b_crt,            # CRT solve (new)
    11: _b_field_refutation,  # refutation with witness (new)
    12: _b_mixed_assembly,    # 2-leaf citation assembly (C3)
}

_TITLES = {
    1: "Subgroup Criterion", 2: "Cyclic Structure", 3: "Kernel and Image",
    4: "Homomorphism Execution", 5: "Quotient Construction", 6: "Orbit Stabilizer",
    7: "Class Equation", 8: "Ideal Criterion", 9: "Quotient Ring", 10: "CRT Solve",
    11: "Field Refutation", 12: "Mixed Algebra Assembly",
}

_SPECS: tuple[_Spec, ...] = tuple(
    _Spec(
        stage=f"40.{i}",
        registry=f"abstract_algebra_assembly_40_{i}",
        class_name=f"AbstractAlgebraAssembly40_{i}Generator",
        title=_TITLES[i],
        problem_type=f"abstract_algebra_assembly_40_{i}",
        builder=_BUILDERS[i],
    )
    for i in range(1, 13)
)


def _register(spec: _Spec) -> None:
    cls = type(spec.class_name, (_Stage40Base,), {"_spec": spec})
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
