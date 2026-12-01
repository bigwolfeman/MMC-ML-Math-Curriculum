"""Band 9 beside siblings (foundations-strategy.md §8, SIB-BESIDE-G9).

The band-9 verdict lanes each drew ONE verdict (a `validate_*` lane always
answered the valid label, a `reject_*` lane always the reject label), and
several templates stated the verdict ("both equal", "but"). A sibling here
asks one question template bank for both verdicts and draws the verdict
independently of the template, 50/50 (§8 B-1). The valid polarity is an
existence statement (§8 B-2), and the question states every value the
statement needs.

- 9.10 ``altitude_claim`` (beside 9.4 validate_altitude / reject_altitude_claim):
  right triangle ACB with altitude CD, AD = p, DB = q; is CD = h possible?
  Generated configurations p = k·a², q = k·b², valid h = k·a·b (§8 B-4: no
  fixed tables); a reject draw moves h by 1-3.
- 9.11 ``common_height_claim`` (beside 9.6 validate_common_height /
  reject_height_mismatch): B on segment AC with AB:BC = m:n; can the areas of
  ABD and CBD be X and Y? Valid iff X·n = Y·m.
- 9.12 ``correspondence_claim`` (beside 9.5 reject_correspondence /
  validate_similarity_ratios): a proposed similarity A, B, C -> D, E, F with
  AB:DE = m:n, BC and EF stated; valid iff BC·n = EF·m (§8 B-17: ratio and both
  corresponding sides stated; the Lean statement asserts a triangle).
- 9.13 ``hypotenuse_claim`` (beside 9.7 validate_special_ratio /
  reject_hypotenuse_claim): ∠A = 30°, ∠B = 60°, ∠C = 90°, short leg BC = s; is
  the claim AB = c valid (§8 B-7: a verdict question, not "the ratio")? And
  ``short_leg_sides`` (beside 9.7 unit_short_boundary, §8 B-3): the short leg is
  drawn, the answer is (BC, AC, AB).
- 9.14 ``isosceles_claim`` (beside 9.3 validate_isosceles_angles /
  reject_isosceles_angles): AB = AC and the claim ∠A = a°, ∠B = b°, ∠C = c°
  (§8 B-16: the vertex of every angle is named). Valid iff b = c and
  a + b + c = 180. A reject draw either splits the base angles (the sum stays
  180) or moves the apex (the base angles stay equal), so neither test alone
  decides the verdict.
- 9.15 ``triangle_claim`` (beside 9.1 validate_triangle_sum /
  reject_triangle_sum): the claim ∠A = a°, ∠B = b°, ∠C = c°; valid iff the sum
  is 180.
- 9.16 ``parallel_claim`` (beside 9.2 converse_parallel_check /
  reject_parallel_claim): the transversal meets l at B and m at C, F is beyond
  C, A on l and D on m are on one side of the transversal (§8 B-15: the
  question says where each angle sits). Parallel iff ∠ABC = ∠DCF.

Traces use the Stage 9-11 geometry DSL (``traces/geometry.py``): given, goal,
use, fact, then one computation per `$...$` line, and a `check:` line that
compares two computed values (no prose line in math mode, §8 B-12). Degrees
only: one angle unit per template bank (§8 B-16).
"""

from __future__ import annotations

import math
import random

from olympiad_data.core.symbol_spin import SCRATCH_MINUS
from olympiad_data.core.types import Domain
from olympiad_data.generators.beside_siblings._common import Draw, SiblingGenerator, fmt_int
from olympiad_data.generators.geometry.strategy_common import canonical_dsl as dsl
from olympiad_data.generators.geometry.strategy_common import canonical_step as step
from olympiad_data.generators.registry import GeneratorRegistry


def _coprime_pair(rng: random.Random, lo: int, hi: int) -> tuple[int, int]:
    while True:
        a, b = rng.randint(lo, hi), rng.randint(lo, hi)
        if math.gcd(a, b) == 1:
            return a, b


def _miss(rng: random.Random, value: int) -> int:
    """A wrong claim near the right value: value ± 1..3, positive."""
    while True:
        bad = value + rng.choice((-3, -2, -1, 1, 2, 3))
        if bad > 0:
            return bad


def _ratio(m: int, n: int) -> str:
    """A part ratio `m:n` in lowest terms, both parts written (so a ratio is
    always two question numbers, also when n = 1)."""
    return f"{fmt_int(m)}:{fmt_int(n)}"


# --------------------------------------------------------------------- 9.10

_ALTITUDE_Q = (
    "In right triangle $ABC$ with the right angle at $C$, the altitude $CD$ meets the hypotenuse at $D$, "
    "with $AD={p}$ and $DB={q}$. Is $CD={h}$ possible?",
    "The altitude from the right angle $C$ of triangle $ABC$ meets $AB$ at $D$. Given $AD={p}$ and $DB={q}$, "
    "decide whether $CD={h}$ is possible.",
    "Triangle $ABC$ has a right angle at $C$, and $D$ is the foot of the altitude from $C$, with $AD={p}$ and "
    "$DB={q}$. Can the altitude $CD$ be ${h}$?",
)

# --------------------------------------------------------------------- 9.11

_AREA_Q = (
    "Triangles $ABD$ and $CBD$ share vertex $D$, and $B$ lies on segment $AC$ with $AB:BC={r}$. "
    "Can their areas be $[ABD]={x}$ and $[CBD]={y}$?",
    "Point $B$ is on segment $AC$ with $AB:BC={r}$, and $D$ is a point off line $AC$. Decide whether "
    "$[ABD]={x}$ and $[CBD]={y}$ are possible.",
    "$B$ divides segment $AC$ so that $AB:BC={r}$. For a point $D$, is it possible that $[ABD]={x}$ and "
    "$[CBD]={y}$?",
)

# --------------------------------------------------------------------- 9.12

_SIM_Q = (
    "A proposed similarity of triangles sends $A$, $B$, $C$ to $D$, $E$, $F$. If $AB:DE={r}$, $BC={b}$, "
    "and $EF={e}$, is the correspondence valid?",
    "Triangle $ABC$ is claimed similar to triangle $DEF$ with $A$, $B$, $C$ matched to $D$, $E$, $F$. "
    "Given $AB:DE={r}$, $BC={b}$ and $EF={e}$, decide whether the correspondence is valid.",
    "With $A\\to D$, $B\\to E$, $C\\to F$, a similarity is proposed where $AB:DE={r}$, $BC={b}$ and $EF={e}$. "
    "Can it be valid?",
)

# --------------------------------------------------------------------- 9.13

_HYP_Q = (
    "In triangle $ABC$, $\\angle A=30°$, $\\angle B=60°$ and $\\angle C=90°$. The short leg is $BC={s}$, "
    "and the hypotenuse is claimed to be $AB={c}$. Does the claim hold?",
    "Triangle $ABC$ has angles $\\angle A=30°$, $\\angle B=60°$, $\\angle C=90°$ and short leg $BC={s}$. "
    "Decide whether $AB={c}$ is a valid hypotenuse.",
    "For triangle $ABC$ with $\\angle A=30°$, $\\angle B=60°$, $\\angle C=90°$ and $BC={s}$, "
    "is the claim $AB={c}$ valid?",
)

_SIDES_Q = (
    "In triangle $ABC$, $\\angle A=30°$, $\\angle B=60°$ and $\\angle C=90°$, with short leg $BC={s}$. "
    "Give $(BC, AC, AB)$.",
    "Triangle $ABC$ has $\\angle A=30°$, $\\angle B=60°$, $\\angle C=90°$ and $BC={s}$. Find the side "
    "lengths as $(BC, AC, AB)$.",
    "For triangle $ABC$ with $\\angle A=30°$, $\\angle B=60°$, $\\angle C=90°$ and short leg "
    "$BC={s}$, write the sides as $(BC, AC, AB)$.",
)

# --------------------------------------------------------------------- 9.14

_ISO_Q = (
    "Triangle $ABC$ with $AB=AC$ is claimed to have $\\angle A={a}°$, $\\angle B={b}°$, $\\angle C={c}°$. "
    "Is it consistent?",
    "In triangle $ABC$, $AB=AC$. Decide whether $\\angle A={a}°$, $\\angle B={b}°$, $\\angle C={c}°$ is "
    "possible.",
    "Can triangle $ABC$ with $AB=AC$ have $\\angle A={a}°$, $\\angle B={b}°$, $\\angle C={c}°$?",
)

# --------------------------------------------------------------------- 9.15

_TRI_Q = (
    "A triangle $ABC$ is claimed to have $\\angle A={a}°$, $\\angle B={b}°$ and $\\angle C={c}°$. Is the "
    "claim valid?",
    "Decide whether a triangle $ABC$ can have $\\angle A={a}°$, $\\angle B={b}°$ and $\\angle C={c}°$.",
    "Can the angles of triangle $ABC$ be $\\angle A={a}°$, $\\angle B={b}°$ and $\\angle C={c}°$?",
)

# --------------------------------------------------------------------- 9.16

_PAR_Q = (
    "A transversal meets line $l$ at $B$ and line $m$ at $C$, and $F$ lies on it beyond $C$. Points $A$ on $l$ "
    "and $D$ on $m$ are on the same side of the transversal, with $\\angle ABC={t}°$ and $\\angle DCF={u}°$. "
    "Is $l∥m$?",
    "Line $BC$ crosses line $l$ at $B$ and line $m$ at $C$; $F$ is on ray $BC$ beyond $C$. With $A$ on $l$ and "
    "$D$ on $m$ on one side of $BC$, $\\angle ABC={t}°$ and $\\angle DCF={u}°$. Decide whether $l∥m$.",
    "The corresponding angles $\\angle ABC={t}°$ at $B$ and $\\angle DCF={u}°$ at $C$ are formed by a "
    "transversal through $B$ on $l$ and $C$ on $m$, with $F$ beyond $C$ and $A$, $D$ on one side of it. "
    "Does $l∥m$ hold?",
)


def _deg(v: int) -> str:
    return f"{SCRATCH_MINUS if v < 0 else ''}{abs(v)}°"


def _rel(ok: bool) -> str:
    return "=" if ok else "≠"


class _G9(SiblingGenerator):
    DOMAIN = Domain.GEOMETRY


@GeneratorRegistry.register("altitude_claim_9_10")
class AltitudeClaimGenerator(_G9):
    STAGE = "9.10"
    BESIDE_OF = "9.4"
    FAMILY = "altitude_claim"
    LANES = (("altitude_claim", "_altitude_claim"),)

    def _altitude_claim(self, rng: random.Random) -> Draw:
        k = rng.randint(1, 12)
        a, b = _coprime_pair(rng, 1, 9)
        p, q, h_true = k * a * a, k * b * b, k * a * b
        valid = rng.random() < 0.5
        h = h_true if valid else _miss(rng, h_true)
        label = "valid altitude" if valid else "reject altitude claim"
        question = rng.choice(_ALTITUDE_Q).format(p=fmt_int(p), q=fmt_int(q), h=fmt_int(h))
        rel = "=" if valid else "≠"
        steps = (
            dsl(f"given: right_triangle(ACB), altitude(CD), AD={fmt_int(p)}, DB={fmt_int(q)}, claim(CD={fmt_int(h)})", "given"),
            dsl("goal: accept_or_reject", "goal"),
            dsl("use: right_triangle_altitude_precondition", "use_theorem"),
            dsl("fact: CD²=AD·DB", "fact"),
            step(f"CD²={fmt_int(h)}×{fmt_int(h)}={fmt_int(h * h)}", "square_altitude"),
            step(f"AD·DB={fmt_int(p)}×{fmt_int(q)}={fmt_int(p * q)}", "segment_product"),
            dsl(f"check: {fmt_int(h * h)}{rel}{fmt_int(p * q)}", "check"),
        )
        return Draw(question=question, steps=steps, answer=label, instance=[p, q, h],
                    branch=label, data={"p": p, "q": q, "h": h})


@GeneratorRegistry.register("common_height_claim_9_11")
class CommonHeightClaimGenerator(_G9):
    STAGE = "9.11"
    BESIDE_OF = "9.6"
    FAMILY = "common_height_claim"
    LANES = (("common_height_claim", "_common_height_claim"),)

    def _common_height_claim(self, rng: random.Random) -> Draw:
        m, n = _coprime_pair(rng, 1, 12)
        u = rng.randint(1, 60)
        x_true, y = m * u, n * u
        valid = rng.random() < 0.5
        x = x_true if valid else _miss(rng, x_true)
        label = "consistent equal heights" if valid else "reject common-height claim"
        question = rng.choice(_AREA_Q).format(r=_ratio(m, n), x=fmt_int(x), y=fmt_int(y))
        rel = "=" if valid else "≠"
        steps = (
            dsl(f"given: B∈AC, AB:BC={_ratio(m, n)}, [ABD]={fmt_int(x)}, [CBD]={fmt_int(y)}, common_height(D,AC)", "given"),
            dsl("goal: accept_or_reject", "goal"),
            dsl("use: area_ratio_common_height_precondition", "use_theorem"),
            dsl("fact: [ABD]/[CBD]=AB/BC", "fact"),
            step(f"[ABD]·{fmt_int(n)}={fmt_int(x)}×{fmt_int(n)}={fmt_int(x * n)}", "cross_left"),
            step(f"[CBD]·{fmt_int(m)}={fmt_int(y)}×{fmt_int(m)}={fmt_int(y * m)}", "cross_right"),
            dsl(f"check: {fmt_int(x * n)}{rel}{fmt_int(y * m)}", "check"),
        )
        return Draw(question=question, steps=steps, answer=label, instance=[m, n, x, y],
                    branch=label, data={"m": m, "n": n, "x": x, "y": y})


@GeneratorRegistry.register("correspondence_claim_9_12")
class CorrespondenceClaimGenerator(_G9):
    STAGE = "9.12"
    BESIDE_OF = "9.5"
    FAMILY = "correspondence_claim"
    LANES = (("correspondence_claim", "_correspondence_claim"),)

    def _correspondence_claim(self, rng: random.Random) -> Draw:
        # u is drawn before the ratio so 9.12 and 9.11 do not draw the same
        # numbers at the same seed (band-15 §8 B-4 class).
        u = rng.randint(1, 60)
        m, n = _coprime_pair(rng, 1, 12)
        b_true, e = m * u, n * u
        valid = rng.random() < 0.5
        b = b_true if valid else _miss(rng, b_true)
        label = "valid correspondence" if valid else "reject correspondence"
        question = rng.choice(_SIM_Q).format(r=_ratio(m, n), b=fmt_int(b), e=fmt_int(e))
        rel = "=" if valid else "≠"
        steps = (
            dsl(f"given: ABC→DEF, AB:DE={_ratio(m, n)}, BC={fmt_int(b)}, EF={fmt_int(e)}", "given"),
            dsl("goal: BC/EF=AB/DE?", "goal"),
            dsl("use: similar_triangle_precondition", "use_theorem"),
            dsl("fact: BC/EF=AB/DE", "fact"),
            step(f"BC·{fmt_int(n)}={fmt_int(b)}×{fmt_int(n)}={fmt_int(b * n)}", "cross_left"),
            step(f"EF·{fmt_int(m)}={fmt_int(e)}×{fmt_int(m)}={fmt_int(e * m)}", "cross_right"),
            dsl(f"check: {fmt_int(b * n)}{rel}{fmt_int(e * m)}", "check"),
        )
        return Draw(question=question, steps=steps, answer=label, instance=[m, n, b, e],
                    branch=label, data={"m": m, "n": n, "b": b, "e": e})


@GeneratorRegistry.register("special_right_claim_9_13")
class SpecialRightClaimGenerator(_G9):
    STAGE = "9.13"
    BESIDE_OF = "9.7"
    FAMILY = "special_right_claim"
    LANES = (("hypotenuse_claim", "_hypotenuse_claim"), ("short_leg_sides", "_short_leg_sides"))

    @staticmethod
    def _short_leg(rng: random.Random) -> int:
        return rng.randint(1, 999)

    def _hypotenuse_claim(self, rng: random.Random) -> Draw:
        s = self._short_leg(rng)
        valid = rng.random() < 0.5
        c = 2 * s if valid else _miss(rng, 2 * s)
        label = "valid hypotenuse claim" if valid else "reject hypotenuse claim"
        question = rng.choice(_HYP_Q).format(s=fmt_int(s), c=fmt_int(c))
        rel = "=" if valid else "≠"
        steps = (
            dsl(f"given: triangle(ABC), ∠A=30°, ∠B=60°, ∠C=90°, BC={fmt_int(s)}, claim(AB={fmt_int(c)})", "given"),
            dsl("goal: accept_or_reject", "goal"),
            dsl("use: thirty_sixty_ninety_precondition", "use_theorem"),
            dsl("fact: AB=2·BC", "fact"),
            step(f"2·BC=2×{fmt_int(s)}={fmt_int(2 * s)}", "double_short_leg"),
            dsl(f"check: {fmt_int(c)}{rel}{fmt_int(2 * s)}", "check"),
        )
        return Draw(question=question, steps=steps, answer=label, instance=["claim", s, c],
                    branch=label, data={"s": s, "c": c, "kind": "claim"})

    def _short_leg_sides(self, rng: random.Random) -> Draw:
        s = self._short_leg(rng)
        answer = f"({fmt_int(s)}, {fmt_int(s)}√3, {fmt_int(2 * s)})" if s != 1 else "(1, √3, 2)"
        question = rng.choice(_SIDES_Q).format(s=fmt_int(s))
        steps = (
            dsl(f"given: triangle(ABC), ∠A=30°, ∠B=60°, ∠C=90°, BC={fmt_int(s)}", "given"),
            dsl("goal: (BC, AC, AB)", "goal"),
            dsl("use: thirty_sixty_ninety_ratio", "use_theorem"),
            dsl("fact: BC:AC:AB=1:√3:2", "fact"),
            step(f"AC=√3·BC={fmt_int(s)}√3" if s != 1 else "AC=√3·BC=√3", "long_leg"),
            step(f"AB=2·BC=2×{fmt_int(s)}={fmt_int(2 * s)}", "hypotenuse"),
            dsl(f"check: AC²+BC²=3·{fmt_int(s)}²+{fmt_int(s)}²=4·{fmt_int(s * s)}={fmt_int(4 * s * s)}={fmt_int(2 * s)}²=AB²", "check"),
        )
        return Draw(question=question, steps=steps, answer=answer, instance=["sides", s],
                    branch="sides", data={"s": s, "kind": "sides"})


@GeneratorRegistry.register("isosceles_claim_9_14")
class IsoscelesClaimGenerator(_G9):
    STAGE = "9.14"
    BESIDE_OF = "9.3"
    FAMILY = "isosceles_claim"
    LANES = (("isosceles_claim", "_isosceles_claim"),)

    def _isosceles_claim(self, rng: random.Random) -> Draw:
        base = rng.randint(1, 89)
        a, b, c = 180 - 2 * base, base, base
        valid = rng.random() < 0.5
        if not valid:
            d = rng.randint(1, 3)
            if rng.random() < 0.5 and base > d:
                b, c = base + d, base - d  # base angles split, the sum stays 180
            else:
                a = a + d if a + d < 180 else a - d  # apex moved, base angles stay equal
        label = "consistent isosceles angles" if valid else "reject isosceles claim"
        question = rng.choice(_ISO_Q).format(a=a, b=b, c=c)
        total = a + b + c
        steps = (
            dsl(f"given: isosceles(ABC,AB=AC), claim(∠A={a}°, ∠B={b}°, ∠C={c}°)", "given"),
            dsl("goal: accept_or_reject", "goal"),
            dsl("use: isosceles_base_angle_precondition", "use_theorem"),
            dsl("fact: AB=AC⇒∠B=∠C, ∠A+∠B+∠C=180°", "fact"),
            step(f"∠B−∠C={b}°−{c}°={_deg(b - c)}", "base_difference"),
            step(f"∠A+∠B+∠C={a}°+{b}°+{c}°={total}°", "angle_sum"),
            dsl(f"check: {_deg(b - c)}{_rel(b == c)}0°, {total}°{_rel(total == 180)}180°", "check"),
        )
        return Draw(question=question, steps=steps, answer=label, instance=[a, b, c],
                    branch=label, data={"a": a, "b": b, "c": c})


@GeneratorRegistry.register("triangle_claim_9_15")
class TriangleClaimGenerator(_G9):
    STAGE = "9.15"
    BESIDE_OF = "9.1"
    FAMILY = "triangle_claim"
    LANES = (("triangle_claim", "_triangle_claim"),)

    def _triangle_claim(self, rng: random.Random) -> Draw:
        a = rng.randint(1, 178)
        b = rng.randint(1, 179 - a)
        c = 180 - a - b
        valid = rng.random() < 0.5
        if not valid:
            c = _miss(rng, c)
        label = "valid triangle angles" if valid else "reject triangle claim"
        question = rng.choice(_TRI_Q).format(a=a, b=b, c=c)
        total = a + b + c
        steps = (
            dsl(f"given: triangle(ABC), claim(∠A={a}°, ∠B={b}°, ∠C={c}°)", "given"),
            dsl("goal: accept_or_reject", "goal"),
            dsl("use: triangle_angle_sum_precondition", "use_theorem"),
            dsl("fact: ∠A+∠B+∠C=180°", "fact"),
            step(f"∠A+∠B+∠C={a}°+{b}°+{c}°={total}°", "angle_sum"),
            dsl(f"check: {total}°{_rel(total == 180)}180°", "check"),
        )
        return Draw(question=question, steps=steps, answer=label, instance=[a, b, c],
                    branch=label, data={"a": a, "b": b, "c": c})


@GeneratorRegistry.register("parallel_claim_9_16")
class ParallelClaimGenerator(_G9):
    STAGE = "9.16"
    BESIDE_OF = "9.2"
    FAMILY = "parallel_claim"
    LANES = (("parallel_claim", "_parallel_claim"),)

    def _parallel_claim(self, rng: random.Random) -> Draw:
        t = rng.randint(1, 179)
        valid = rng.random() < 0.5
        u = t
        if not valid:
            while u == t or not 1 <= u <= 179:
                u = t + rng.choice((-3, -2, -1, 1, 2, 3))
        label = "parallel" if valid else "not parallel"
        question = rng.choice(_PAR_Q).format(t=t, u=u)
        steps = (
            dsl(f"given: transversal(BC), B∈l, C∈m, Sbtw(B,C,F), same_side(A,D), ∠ABC={t}°, ∠DCF={u}°", "given"),
            dsl("goal: l∥m?", "goal"),
            dsl("use: corresponding_angles_converse", "use_theorem"),
            dsl("fact: l∥m⇔∠ABC=∠DCF", "fact"),
            step(f"∠ABC−∠DCF={t}°−{u}°={_deg(t - u)}", "angle_difference"),
            dsl(f"check: {_deg(t - u)}{_rel(t == u)}0°", "check"),
        )
        return Draw(question=question, steps=steps, answer=label, instance=[t, u],
                    branch=label, data={"t": t, "u": u})
