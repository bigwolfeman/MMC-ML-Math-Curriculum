"""Breadth verified-goal cluster c3: stages 77 (numerical), 78 (information/
learning), 79 (modeling/dimensional), 80 (measure/probability).

Mirrors the stage-71 builder in ``verified_goal_breadth``: each substage emits
one ``check: verified_goal data=b64:<payload>`` leaf whose every certified
quantity is COMPUTED here with the same exact arithmetic the oracle replays
(``certification/oracles/_ops_dynamics.py`` for 77,
``_ops_information.py`` for 78/79/80) — payloads are true by construction,
never asserted. Assembly substages (77.8, 78.9, 79.8, 80.8) get the
proof-graph block from the shared base and certify C3.

Exactness rules honored (PLAN §3.7-§3.10 + ops audit):
- 77 is float-free: ROUND_HALF_UP replay via ``decimal.Decimal``; Newton /
  quadrature / difference quotients as exact ``Fraction``s; bisection uses a
  non-square radicand so no midpoint ever lands on the root.
- 78 entropy/CE only ever sees DYADIC probabilities (log2 exact integer); MI
  tables split dyadic vs symbolic (coef, ratio) terms exactly like the oracle.
- 79 dimensions travel as integer exponent 4-vectors (M, L, T, Theta);
  ``dim_vector_check`` selects add/mul via the ``mode`` field (NOT ``op``).
- 80 densities are degree <= 2 with exact antiderivatives; nonnegativity is
  decided at endpoints + interior vertex, mirrored from the oracle.
"""

from __future__ import annotations

import functools
import itertools
import math
import random
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

from olympiad_data.generators.verified_goal_breadth import register_root

_CHECK_ID_77 = "verified_numerical_exact"
_CHECK_ID_78 = "verified_information_learning_exact"
_CHECK_ID_79 = "verified_modeling_exact"
_CHECK_ID_80 = "verified_measure_probability_exact"


def _p(value: Fraction | int) -> list[int]:
    """Emit a Fraction/int as the oracle's [num, den] pair (den > 0)."""

    frac = Fraction(value)
    return [frac.numerator, frac.denominator]


def _fs(value: Fraction | int) -> str:
    frac = Fraction(value)
    if frac.denominator == 1:
        return str(frac.numerator)
    return f"{frac.numerator}/{frac.denominator}"


def _poly_eval(coeffs: list[Fraction], x: Fraction) -> Fraction:
    total = Fraction(0)
    for coefficient in reversed(coeffs):
        total = total * x + coefficient
    return total


def _poly_derivative(coeffs: list[Fraction]) -> list[Fraction]:
    if len(coeffs) <= 1:
        return [Fraction(0)]
    return [coefficient * power for power, coefficient in enumerate(coeffs)][1:]


def _poly_integrate(coeffs: list[Fraction], lo: Fraction, hi: Fraction) -> Fraction:
    anti = [Fraction(0)] + [c / (power + 1) for power, c in enumerate(coeffs)]
    return _poly_eval(anti, hi) - _poly_eval(anti, lo)


def _is_pow2(value: int) -> bool:
    return value >= 1 and value & (value - 1) == 0


def _dyadic_log2(value: Fraction) -> int:
    """Exact log2 of a positive power-of-two rational (caller guarantees)."""

    return value.numerator.bit_length() - value.denominator.bit_length()


# ---------------------------------------------------------------------------
# Stage 77 -- Numerical and Approximation Methods
# ---------------------------------------------------------------------------

# D-12 (2026-08-01). 12 radicands were the whole instance space of 77.3 (x 2
# halving counts x 2 rejection widths = 48) and the first 7 the whole space of
# 77.8 (7). sqrt(c) is irrational for every non-square, which is the only
# property either stage needs -- `_bisect_chain` relies on no midpoint being a
# root -- so the list extends to 60 for free. The starting bracket is what
# actually decides trace LENGTH (one line per halving), not c.
_NON_SQUARES = tuple(c for c in range(2, 61) if math.isqrt(c) ** 2 != c)


# 77.6 finite-difference instance knobs. The renderer
# (`verified_goal_steps_c2._finite_difference`) derives the sample points, puts
# every rational evaluation over a common denominator as its own step, and
# writes the reciprocal flip and the reduce as separate steps. Every digit is
# a token and U+2212 is two, so the cost is set by numerator size and by how
# many rational sample points a draw has. The old instance (degree 3, |x|<=3,
# h in ±{1,1/2,1/4}, any rule) measured 625 worst against the 512 ceiling once
# the derivation was honest. Step denominators are therefore keyed by trace
# shape, (cubic?, centered?): a centered rule has two rational points, and a
# cubic term has the longest numerators. Chosen by measurement
# (scripts/audit_token_budget.py, 5000 draws): worst 502, and the bound
# "longest trace + longest question template" is 503. |x|<=3 gave 507/511.
# See .agents/notes/implemented/bug-fix/2026-09-03-stage-77-6-finite-difference-lcd.md.
FD_MAX_DEGREE = 3
FD_COEFF_BOUND = 5
FD_X_BOUND = 2
FD_H_DENOMS: dict[tuple[bool, bool], tuple[int, ...]] = {
    (False, False): (1, 2, 4),
    (False, True): (1, 2),
    (True, False): (1, 2),
    (True, True): (1,),
}


def _small_poly(rng: random.Random, max_degree: int = 3, coeff_bound: int = 5,
                 lead_choices: tuple[int, ...] = (-3, -2, -1, 1, 2, 3)) -> list[Fraction]:
    degree = rng.randint(1, max_degree)
    coeffs = [Fraction(rng.randint(-coeff_bound, coeff_bound)) for _ in range(degree)]
    lead = rng.choice(lead_choices)
    coeffs.append(Fraction(lead))
    return coeffs


def _emit_poly(coeffs: list[Fraction]) -> list:
    return [c.numerator if c.denominator == 1 else _p(c) for c in coeffs]


def _bisect_chain(c: int, halves: int, pad_lo: int = 0,
                  pad_hi: int = 0) -> list[tuple[Fraction, Fraction]]:
    """Bracket chain for f = x^2 - c (c non-square: no midpoint is a root).

    ``pad_lo``/``pad_hi`` widen the STARTING bracket to
    [isqrt(c) - pad_lo, isqrt(c) + 1 + pad_hi]. Both ends still bracket the root
    -- isqrt(c) < sqrt(c) < isqrt(c)+1 strictly for a non-square, so shrinking
    lo and growing hi only strengthens f(lo) < 0 < f(hi) -- and the halving
    count, not the width, is what sets the rendered line count. Callers must
    keep ``pad_lo <= isqrt(c)`` so the bracket stays on the nonnegative axis
    (see ``_BISECT_PADS``).
    """

    f = lambda x: x * x - c  # noqa: E731
    lo = Fraction(math.isqrt(c) - pad_lo)
    hi = Fraction(math.isqrt(c) + 1 + pad_hi)
    brackets = [(lo, hi)]
    for _ in range(halves):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) < 0:
            hi = mid
        else:
            lo = mid
        brackets.append((lo, hi))
    return brackets


def _decimal_value(rng: random.Random) -> Decimal:
    int_part = rng.randint(0, 99)
    n_frac = rng.randint(3, 5)
    digits = [rng.randint(0, 9) for _ in range(n_frac)]
    if rng.random() < 0.5:
        digits[-1] = 5  # bias toward exact half-way cases
    if int_part == 0 and all(d == 0 for d in digits):
        digits[0] = 9  # keep the value nonzero (sigfig mode needs it)
    return Decimal(f"{int_part}." + "".join(str(d) for d in digits))


def _numerical77_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_numerical_" + stage.replace(".", "_")
    leaf = "L_num"

    if stage == "77.1":  # Rounding and Sig Figs (round_half_up)
        value = _decimal_value(rng)
        mode = rng.choice(["dp", "dp", "sigfig"])
        if rng.random() < 0.25:  # carry-across-magnitude family (9.995 -> 10.00)
            nines = rng.randint(1, 2)
            value = Decimal("9" * nines + "." + "9" * rng.randint(2, 3) + "5")
        if mode == "dp":
            places = rng.randint(0, max(0, -value.as_tuple().exponent - 1))
            quantum = Decimal(1).scaleb(-places)
        else:
            places = rng.randint(1, 4)
            quantum = Decimal(1).scaleb(value.adjusted() - places + 1)
        rounded = value.quantize(quantum, rounding=ROUND_HALF_UP)
        result = format(rounded, "f")
        checks = [{"op": "round_half_up", "value": str(value), "mode": mode,
                   "places": places, "result": result}]
        answer = result
        surface = f"round_half_up({value}, {mode}={places})"

    elif stage == "77.2":  # Error Propagation (error_propagation_first_order)
        dx = Fraction(1, rng.choice([50, 100, 200, 500, 1000]))
        deriv = Fraction(rng.choice([-9, -5, -3, -2, 2, 3, 4, 5, 7]), rng.choice([1, 1, 2]))
        abs_bound = abs(deriv) * dx
        check = {"op": "error_propagation_first_order", "dx_bound": _p(dx),
                 "deriv_at_x": _p(deriv), "abs_bound": _p(abs_bound)}
        # The question states the inputs the trace multiplies (|Δx|, f′(x), f(x)), not
        # the product |Δy| the trace derives: two (f′(x), |Δx|) pairs with one product
        # printed one question (Q-DSL W3), and the product was the trace's own result.
        if rng.random() < 0.3:  # f(x) = 0: relative error undefined (reject leaf)
            check["f_at_x"] = _p(Fraction(0))
            check["rel_undefined"] = True
            answer = "rel_undefined"
            # `rel undefined` used to be spelled out here; f(x)=0 is the premise,
            # that the relative bound does not exist is the conclusion.
            surface = f"|Δx|≤{_fs(dx)}, f′(x)={_fs(deriv)}, f(x)=0"
        else:
            f_at_x = Fraction(rng.choice([-8, -6, -4, -2, 2, 3, 4, 6, 9]), rng.choice([1, 1, 2]))
            rel = abs_bound / abs(f_at_x)
            check["f_at_x"] = _p(f_at_x)
            check["rel_bound"] = _p(rel)
            answer = f"rel={_fs(rel)}"
            surface = f"|Δx|≤{_fs(dx)}, f′(x)={_fs(deriv)}, f(x)={_fs(f_at_x)}"
        checks = [check]

    elif stage == "77.3":  # Bisection Invariants (bisection_bracket)
        # Both lanes state f, the STARTING bracket and the halving count, and
        # nothing else. They used to state their own conclusions instead --
        # "f>0 at both ends" is the rejection verdict, and `-> [lo,hi]` on the
        # other lane is the accepted answer -- which also made the two lanes
        # tellable apart before evaluating a single endpoint.
        # D-12 (2026-08-01). 12 radicands x 2 halving counts (accepting lane) or
        # x 2 rejection widths = 48 instances, saturated at 400 draws. Three
        # knobs widen without touching the derivation: the radicand list (now
        # 53 non-squares), the STARTING bracket -- the halving count, not the
        # width, decides how many lines render -- and the rejecting lane's gap.
        c = rng.choice(_NON_SQUARES)
        if rng.random() < 0.3:  # no-sign-change rejection: both endpoints past the root
            lo = Fraction(math.isqrt(c) + 1)
            hi = lo + rng.randint(1, 4)
            checks = [{"op": "bisection_bracket", "poly": [-c, 0, 1],
                       "lo": _p(lo), "hi": _p(hi), "gate": False}]
            answer = "no_sign_change"
            surface = f"f=x^2-{c} on [{_fs(lo)},{_fs(hi)}], 0 halvings"
        else:
            # Halvings capped at 2-3 (was 2-5): denominators double per halving,
            # so 4-5 halvings alone pushed this stage over the 512-token
            # ceiling even with nothing else in the trace. Every kept halving
            # is still a fully-derived midpoint+sign-test line -- shrinking
            # the instance (fewer subintervals), not the derivation.
            chain = _bisect_chain(c, rng.randint(2, 3),
                                  pad_lo=rng.randint(0, min(2, math.isqrt(c))),
                                  pad_hi=rng.randint(0, 2))
            lo, hi = chain[-1]
            checks = [{"op": "bisection_bracket", "poly": [-c, 0, 1],
                       "brackets": [[_p(a), _p(b)] for a, b in chain]}]
            answer = f"bracket={_fs(lo)}..{_fs(hi)}"
            surface = (f"f=x^2-{c} on [{_fs(chain[0][0])},{_fs(chain[0][1])}], "
                       f"{len(chain) - 1} halvings")

    elif stage == "77.4":  # Newton Root Step (newton_root_step)
        c = rng.randint(2, 30)
        if rng.random() < 0.25:  # p'(0) = 0 on x^2 - c: zero-derivative rejection
            checks = [{"op": "newton_root_step", "poly": [-c, 0, 1],
                       "x0_num": 0, "x0_den": 1, "zero_derivative": True}]
            answer = "zero_derivative"
            # f'(0)=0 was the rejection verdict stated as a given; x0=0 is the
            # premise, and the trace's own gate derives f'(x0)=2x0=0 from it.
            surface = f"f=x^2-{c}, x0=0"
        else:
            x0 = Fraction(rng.choice([-7, -5, -3, -2, 1, 2, 3, 4, 5, 7]), rng.choice([1, 1, 2, 4]))
            x1 = x0 - (x0 * x0 - c) / (2 * x0)
            checks = [{"op": "newton_root_step", "poly": [-c, 0, 1],
                       "x0_num": x0.numerator, "x0_den": x0.denominator,
                       "x1_num": x1.numerator, "x1_den": x1.denominator}]
            answer = f"x1={_fs(x1)}"
            surface = f"f=x^2-{c}, x0={_fs(x0)}"

    elif stage == "77.5":  # Trapezoid/Midpoint (quadrature_trap_mid)
        # n capped at 1-4 and degree capped at 2 (was n<=8, degree<=3): the
        # renderer shows every node evaluation in full, so a cubic integrand
        # with 8 subintervals means 9 fully-expanded evaluations at
        # denominator-512 fractions -- 1100+ tokens on its own. Fewer
        # subintervals is fewer LINES, each still completely derived; this is
        # the "shrink the instance" fix, not a shortened derivation.
        coeffs = _small_poly(rng, max_degree=2, coeff_bound=3, lead_choices=(-2, -1, 1, 2))
        lo = Fraction(rng.randint(-2, 0))
        hi = lo + rng.randint(1, 2)
        n = rng.randint(1, 2)
        rule = rng.choice(["trapezoid", "midpoint"])
        h = (hi - lo) / n
        if rule == "trapezoid":
            total = (_poly_eval(coeffs, lo) + _poly_eval(coeffs, hi)) / 2
            total += sum(_poly_eval(coeffs, lo + i * h) for i in range(1, n))
        else:
            total = sum(_poly_eval(coeffs, lo + Fraction(2 * i + 1, 2) * h) for i in range(n))
        value = total * h
        checks = [{"op": "quadrature_trap_mid", "poly": _emit_poly(coeffs),
                   "lo": _p(lo), "hi": _p(hi), "n": n, "rule": rule, "value": _p(value)}]
        answer = f"I={_fs(value)}"
        # Was `{rule} n={n} on [lo,hi]: I={value}`: the quadrature answer, and
        # not the integrand it is a quadrature OF. Every node evaluation in the
        # trace reads a coefficient the question never disclosed.
        surface = f"{rule} n={n} for f(x)={_surface_poly(coeffs)} on [{_fs(lo)},{_fs(hi)}]"

    elif stage == "77.6":  # Finite Differences (finite_difference)
        coeffs = _small_poly(rng, max_degree=FD_MAX_DEGREE, coeff_bound=FD_COEFF_BOUND)
        x = Fraction(rng.randint(-FD_X_BOUND, FD_X_BOUND))
        if rng.random() < 0.2:  # h = 0: undefined quotient rejection
            checks = [{"op": "finite_difference", "poly": _emit_poly(coeffs),
                       "x": _p(x), "h": _p(Fraction(0)), "undefined": True}]
            answer = "undefined"
            surface = f"quotient for f(x)={_surface_poly(coeffs)} at x={_fs(x)}, h=0"
        else:
            rule = rng.choice(["forward", "backward", "centered"])
            denominators = FD_H_DENOMS[(len(coeffs) == 4, rule == "centered")]
            h = Fraction(rng.choice([1, 1, 1, -1]), rng.choice(denominators))
            if rule == "forward":
                value = (_poly_eval(coeffs, x + h) - _poly_eval(coeffs, x)) / h
            elif rule == "backward":
                value = (_poly_eval(coeffs, x) - _poly_eval(coeffs, x - h)) / h
            else:
                value = (_poly_eval(coeffs, x + h) - _poly_eval(coeffs, x - h)) / (2 * h)
            checks = [{"op": "finite_difference", "poly": _emit_poly(coeffs),
                       "x": _p(x), "h": _p(h), "rule": rule, "value": _p(value)}]
            answer = f"D={_fs(value)}"
            # Trailing `: {value}` was the answer; f was missing, so the three
            # polynomial evaluations in the trace had nothing to evaluate.
            surface = (f"{rule} quotient for f(x)={_surface_poly(coeffs)} "
                       f"at x={_fs(x)}, h={_fs(h)}")

    elif stage == "77.7":  # Condition Number Lite (condition_number_rel)
        if rng.random() < 0.25:  # x at a root: kappa undefined rejection
            r = rng.randint(-4, 4)
            s = r + rng.choice([-3, -2, -1, 1, 2, 3])
            coeffs = [Fraction(r * s), Fraction(-(r + s)), Fraction(1)]  # (x-r)(x-s)
            checks = [{"op": "condition_number_rel", "poly": _emit_poly(coeffs),
                       "x": _p(Fraction(r)), "undefined": True}]
            answer = "undefined"
            # `f({r})=0` was the rejection verdict; x=r is the premise the trace
            # substitutes into f to reach it.
            # `(x-{r})` with r negative rendered `(x--1)`. One glyph per sign.
            surface = (f"kappa=|x*f'/f| for f(x)=(x{-r:+d})(x{-s:+d}) "
                       f"at x={r}")
        else:
            while True:
                coeffs = _small_poly(rng)
                x = Fraction(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
                f_value = _poly_eval(coeffs, x)
                if f_value != 0:
                    break
            kappa = abs(x * _poly_eval(_poly_derivative(coeffs), x) / f_value)
            checks = [{"op": "condition_number_rel", "poly": _emit_poly(coeffs),
                       "x": _p(x), "kappa": _p(kappa)}]
            answer = f"kappa={_fs(kappa)}"
            surface = (f"kappa=|x*f'/f| for f(x)={_surface_poly(coeffs)} "
                       f"at x={_fs(x)}")

    else:  # 77.8 Approximation Assembly (bisection + Newton + tolerance) -- C3
        # Assembly bundles 3 checks in one leaf (bisection + Newton + abs_diff_lt)
        # so overhead is unavoidably higher than a single-op stage. Fixed at 2
        # halvings (was 2-3) and a smaller radicand pool (was up to 17, now up
        # to 10): fewer/smaller numbers in the bisection block, same 3 checks
        # each still fully derived.
        #
        # D-12 (2026-08-01). Every one of those knobs was FIXED, so the stage
        # replayed exactly 7 instances -- one per radicand -- and 400 draws saw
        # all of them. The two that widen without adding a rendered line are the
        # radicand (the halving count is what costs lines, not c) and the
        # starting bracket. The Newton seed stays AT isqrt(c)+1, and that is a
        # measurement, not a preference: a half-integer seed was tried and hit
        # 517 tokens (x0=13/2 -> x1=349/52 -> the tolerance line prints
        # 121801/2704), over the 512 ceiling. An integer seed keeps x1 on a
        # denominator of 2*x0 <= 16. err < 1 still holds, which the tolerance
        # ladder below needs: |x0^2 - c| <= 2m+1 = 2*x0 - 1 < 2*x0 for
        # m = isqrt(c), so err = ((x0^2-c)/(2*x0))^2 < 1.
        c = rng.choice(_NON_SQUARES)
        chain = _bisect_chain(c, 1, pad_lo=rng.randint(0, min(2, math.isqrt(c))),
                              pad_hi=rng.randint(0, 2))
        x0 = Fraction(math.isqrt(c) + 1)
        x1 = x0 - (x0 * x0 - c) / (2 * x0)
        err = x1 * x1 - c  # > 0 (AM-GM, strict: sqrt(c) irrational)
        k = 0
        while k < 6 and Fraction(1, 10 ** (k + 1)) > err:
            k += 1
        tol = Fraction(1, 10**k)  # largest 10^-k with |x1^2 - c| < tol, verified below
        assert err < tol
        checks = [
            {"op": "bisection_bracket", "poly": [-c, 0, 1],
             "brackets": [[_p(a), _p(b)] for a, b in chain]},
            {"op": "newton_root_step", "poly": [-c, 0, 1],
             "x0_num": x0.numerator, "x0_den": x0.denominator,
             "x1_num": x1.numerator, "x1_den": x1.denominator},
            {"op": "abs_diff_lt", "a": _p(x1 * x1), "b": _p(Fraction(c)), "tol": _p(tol)},
        ]
        answer = f"x1={_fs(x1)}"
        # `Newton x1={x1}` WAS the answer. The starting bracket and x0 replace
        # it: both are inputs to the two checks, and tol has to stay because the
        # third check tests against it -- without it the trace could compare to
        # any power of ten and the target would not be unique.
        surface = (f"sqrt({c}) from [{_fs(chain[0][0])},{_fs(chain[0][1])}], 1 halving, "
                   f"Newton x0={_fs(x0)}, tol {_fs(tol)}")

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_ID_77, "surface": surface, "checks": checks,
    }
    return family, answer, data


# ---------------------------------------------------------------------------
# Stage 78 -- Information Theory and Statistical Learning Lite
# ---------------------------------------------------------------------------

_DYADIC_POOL = (
    (Fraction(1, 2), Fraction(1, 2)),
    (Fraction(1, 2), Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 4)),
    (Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)),
    (Fraction(1, 4), Fraction(1, 2), Fraction(1, 8), Fraction(1, 8)),
    (Fraction(1, 8), Fraction(1, 8), Fraction(1, 4), Fraction(1, 2)),
    (Fraction(1, 2), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8), Fraction(1, 8)),
)

_THETA_POOLS = (
    (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)),
    (Fraction(1, 5), Fraction(2, 5), Fraction(3, 5), Fraction(4, 5)),
    (Fraction(1, 8), Fraction(3, 8), Fraction(5, 8), Fraction(7, 8)),
    (Fraction(1, 3), Fraction(1, 2), Fraction(2, 3)),
)


def _dyadic_dist(rng: random.Random, max_len: int = 5) -> list[Fraction]:
    pool = [dist for dist in _DYADIC_POOL if len(dist) <= max_len] or list(_DYADIC_POOL)
    probs = list(rng.choice(pool))
    rng.shuffle(probs)
    return probs


def _entropy(probs: list[Fraction]) -> Fraction:
    return sum((-p * _dyadic_log2(p) for p in probs if p != 0), Fraction(0))


def _weights_dist(rng: random.Random, length: int, max_weight: int = 5) -> list[Fraction]:
    weights = [rng.randint(1, max_weight) for _ in range(length)]
    total = sum(weights)
    return [Fraction(w, total) for w in weights]


# D-12 (2026-08-01), for 78.9 only. `_THETA_POOLS` holds four hand-written
# candidate sets and 78.9 may use only the two with <= 3 entries, which with
# n <= 4 is a 24-instance space -- fully seen by 400 draws. 78.3 keeps the hand
# written pools (it is not flagged and sits in a different token budget); 78.9
# draws from the ENUMERATED space below instead.
#
# The knob that decides 78.9's token count is not the candidate values but the
# DIGITS the four likelihood lines print. A denominator bound alone is not
# enough and measurement said so: capping lcm(denominators)**n at 1296 (the
# pre-repair worst instance's value, {1/3,1/2,2/3} at n=4, measured 510 tokens
# of a 512 ceiling) still let {3/10,3/5,7/10} through at n=3 and that measured
# 532 -- over -- because its three likelihoods land on three DIFFERENT
# denominators (`L=[63/1000,18/125,147/1000]`) where the old set's shared one
# printed `L=[16/81,1/16,1/81]`. `_MLE_PRINT_COST` counts the digits the
# renderer actually emits, so the bound is on the thing that overflowed.
# 49 is the pre-repair worst instance's own cost -- the budget that admits
# exactly the instances printing no more digits than the widest one the stage
# already shipped, 1,660 of them against 24. It is set at 47 (1,064 instances)
# instead, because measuring at 2,000 draws rather than 400 showed 49 landing at
# 511 tokens against the pre-repair 510: inside the ceiling, but one token of
# headroom on a stage whose question spin can still grow. 47 measures 506, and
# 1,064 instances is 44x the old space either way.
_MLE_DENOMINATOR_BOUND = 1296
_MLE_PRINT_BUDGET = 47


def _mle_print_cost(candidates: tuple, n: int, k: int) -> int:
    """Digits `verified_goal_steps_c3`'s likelihood block writes out.

    Mirrors the four rendered lines (theta^k, (1-theta)^(n-k), L, L scaled to a
    common denominator) plus the candidate list, which appears in both the
    question surface and the `rw:` line.
    """

    def width(value: Fraction) -> int:
        if value.denominator == 1:
            return len(str(value.numerator))
        return len(str(value.numerator)) + 1 + len(str(value.denominator))

    powers = [theta**k for theta in candidates]
    complements = [(1 - theta) ** (n - k) for theta in candidates]
    likelihoods = [a * b for a, b in zip(powers, complements)]
    common = math.lcm(*[value.denominator for value in likelihoods])
    scaled = [value.numerator * (common // value.denominator) for value in likelihoods]
    return (
        sum(width(theta) for theta in candidates)
        + sum(width(value) for value in powers)
        + sum(width(value) for value in complements)
        + sum(width(value) for value in likelihoods)
        + sum(len(str(value)) for value in scaled)
        + len(str(common))
    )


@functools.lru_cache(maxsize=1)
def _enumerate_mle_instances() -> tuple:
    """Deferred, not eager: this walks C(31,3) triples and takes ~60ms, which is
    6% of the whole generators package's import time for a table only 78.9 ever
    reads. The other enumerated spaces in this file cost ~1ms and stay eager."""

    values = sorted({Fraction(p, q) for q in range(2, 11) for p in range(1, q)})
    out = []
    for combo in itertools.combinations(values, 3):
        common = math.lcm(*[value.denominator for value in combo])
        n = 2
        while common**n <= _MLE_DENOMINATOR_BOUND:
            for k in range(n + 1):
                likelihoods = [t**k * (1 - t) ** (n - k) for t in combo]
                best = max(likelihoods)
                if (likelihoods.count(best) == 1
                        and _mle_print_cost(combo, n, k) <= _MLE_PRINT_BUDGET):
                    out.append((combo, n, k, likelihoods.index(best)))
            n += 1
    return tuple(out)


def _mle_enumerated(rng: random.Random):
    """One draw from :func:`_enumerate_mle_instances`, in `_mle_instance`'s shape."""

    candidates, n, k, argmax = rng.choice(_enumerate_mle_instances())
    candidates = list(candidates)
    likelihoods = [theta**k * (1 - theta) ** (n - k) for theta in candidates]
    return k, n, candidates, likelihoods, argmax


def _mle_instance(rng: random.Random, max_n: int = 8, max_candidates: int = 4):
    """(k, n, candidates, likelihoods, argmax) with a UNIQUE maximiser."""

    pools = [pool for pool in _THETA_POOLS if len(pool) <= max_candidates] or list(_THETA_POOLS)
    for _ in range(30):
        candidates = list(rng.choice(pools))
        n = rng.randint(2, max_n)
        k = rng.randint(0, n)
        likelihoods = [theta**k * (1 - theta) ** (n - k) for theta in candidates]
        best = max(likelihoods)
        if likelihoods.count(best) == 1:
            return k, n, candidates, likelihoods, likelihoods.index(best)
    # Deterministic known-unique fallback (PLAN 78.3 worked example family).
    candidates = [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]
    likelihoods = [theta**2 * (1 - theta) for theta in candidates]
    return 2, 3, candidates, likelihoods, 2


def _mi_table_buckets(max_weight: int = 3) -> dict[Fraction, list[tuple[int, int, int, int]]]:
    """Every valid 2x2 nonneg-integer weight tuple (row/col sums > 0) up to
    ``max_weight``, grouped by the exact ``dyadic_part`` it produces.

    A UNIFORM draw over this space lands on ``dyadic_part == 0`` 82.6% of the
    time (measured by enumeration): generic small-integer tables are either
    all-symbolic (no power-of-two ratio anywhere) or land on the independent
    joint (ratio=1, log2=0), and both give 0. That is a guessable-majority
    answer, not a fair 78.2 instance. Drawing the OUTCOME bucket first (see
    ``_mi_instance``) flattens the answer distribution across the 6 reachable
    values instead of collapsing onto one.
    """

    buckets: dict[Fraction, list[tuple[int, int, int, int]]] = {}
    for w00 in range(max_weight + 1):
        for w01 in range(max_weight + 1):
            for w10 in range(max_weight + 1):
                for w11 in range(max_weight + 1):
                    if w00 + w01 == 0 or w10 + w11 == 0:
                        continue  # a row of all zeros is not a distribution
                    if w00 + w10 == 0 or w01 + w11 == 0:
                        continue  # nor is a column
                    if min(w00, w01, w10, w11) > 0:
                        # Require at least one zero cell. All-4-nonzero tables
                        # (e.g. (1,1,1,1), (2,2,2,2), (1,3,3,1)) push every
                        # per-cell line (ratios/fact/eval) to 4 concatenated
                        # terms instead of <=3, which measured 518-538 tokens
                        # -- over the 512 ceiling. A zero cell drops one term
                        # from every one of those lines; every retained
                        # dyadic_part value is still reachable with one.
                        continue
                    weights = [[w00, w01], [w10, w11]]
                    total = w00 + w01 + w10 + w11
                    joint = [[Fraction(w, total) for w in row] for row in weights]
                    row_marg = [sum(row) for row in joint]
                    col_marg = [sum(row[j] for row in joint) for j in range(2)]
                    dyadic_part = Fraction(0)
                    for i, row in enumerate(joint):
                        for j, cell in enumerate(row):
                            if cell == 0:
                                continue
                            ratio = cell / (row_marg[i] * col_marg[j])
                            if _is_pow2(ratio.numerator) and _is_pow2(ratio.denominator):
                                dyadic_part += cell * _dyadic_log2(ratio)
                    buckets.setdefault(dyadic_part, []).append((w00, w01, w10, w11))
    return buckets


_MI_BUCKETS = _mi_table_buckets()
_MI_BUCKET_KEYS = tuple(sorted(_MI_BUCKETS))  # fixed order: reproducible draws


def _mi_instance(rng: random.Random):
    """2x2 joint table + every derived field for 78.2 (mi_table_dyadic).

    Draws the ``dyadic_part`` bucket uniformly first (see
    ``_mi_table_buckets`` for why: raw uniform-weight sampling collapses onto
    0 at 82.6%), then a table inside that bucket uniformly.
    """

    key = rng.choice(_MI_BUCKET_KEYS)
    w00, w01, w10, w11 = rng.choice(_MI_BUCKETS[key])
    weights = [[w00, w01], [w10, w11]]
    total = w00 + w01 + w10 + w11
    joint = [[Fraction(w, total) for w in row] for row in weights]
    row_marg = [sum(row) for row in joint]
    col_marg = [sum(row[j] for row in joint) for j in range(2)]
    dyadic_part = Fraction(0)
    symbolic: list[list[list[int]]] = []
    zero_cells: list[list[int]] = []
    for i, row in enumerate(joint):
        for j, cell in enumerate(row):
            if cell == 0:
                zero_cells.append([i, j])
                continue
            ratio = cell / (row_marg[i] * col_marg[j])
            if _is_pow2(ratio.numerator) and _is_pow2(ratio.denominator):
                dyadic_part += cell * _dyadic_log2(ratio)
            else:
                symbolic.append([_p(cell), _p(ratio)])
    return joint, row_marg, col_marg, dyadic_part, symbolic, zero_cells


# ---------------------------------------------------------------------------
# 78.8 VC dimension -- drawn hypothesis class, computed dimension
# ---------------------------------------------------------------------------
#
# Every instance carries the FULL two-sided proof, because neither half alone
# pins a dimension: d shattered points give only VC>=d, and one non-shattered
# (d+1)-set gives only "that set is not shattered". The classes:
#
#   threshold  H = {x : x >= t}          VC = 1
#   interval   H = {x : a <= x <= b}     VC = 2
#   halfplane  H = {p : u*px + v*py >= w}  VC = 3
#
# The upper-bound argument is INSTANTIATED on drawn points but is generic:
#   * threshold -- h_t on a finite set is a SUFFIX of the sorted points, so a
#     1 before a 0 is unrealizable for any two distinct reals.
#   * interval -- h on a finite set is a CONTIGUOUS RUN of the sorted points,
#     so 1,0,1 is unrealizable for any three distinct reals.
#   * halfplane -- the certificate is a Radon partition (disjoint A, B whose
#     convex hulls share a point z). EVERY 4-point set in the plane admits one
#     (Radon's theorem), and a closed half-plane containing all of A contains
#     z while one excluding all of B excludes z. So the exhibited
#     configuration is an instance of the general argument, not a lucky draw.
#
# Only the LOWER-bound witnesses are class-specific constructions; the oracle
# replays every membership test from the witness itself, so nothing here is
# asserted.

_VC_CLASSES = ("threshold", "interval", "halfplane")


def _halfplane_witness(points: list[tuple[int, int]], subset: tuple[int, ...]):
    """(u, v, w) with u*x+v*y >= w exactly on ``subset`` of three points.

    For a singleton {i} the separating normal is the perpendicular of the
    opposite edge p_j->p_k: it gives n.p_j = n.p_k, and n.p_i differs from
    that common value precisely because the three points are not collinear.
    Orient n toward p_i and take w = n.p_i (so p_i is IN, at equality, and the
    other two are strictly out); negate it for the complementary pair.
    """

    xs = [p[0] for p in points]
    if not subset:
        return 1, 0, max(xs) + 1  # every point strictly below the cut
    if len(subset) == 3:
        return 1, 0, min(xs)  # every point on or above the cut
    odd = subset[0] if len(subset) == 1 else next(
        k for k in range(3) if k not in subset
    )
    j, k = (t for t in range(3) if t != odd)
    dx = points[k][0] - points[j][0]
    dy = points[k][1] - points[j][1]
    u, v = dy, -dx  # perpendicular to the edge p_j -> p_k
    base = u * points[j][0] + v * points[j][1]
    if u * points[odd][0] + v * points[odd][1] < base:
        u, v, base = -u, -v, -base
    if len(subset) == 1:
        u, v, w = u, v, u * points[odd][0] + v * points[odd][1]
    else:
        u, v, w = -u, -v, -base
    # Scaling a half-plane by a POSITIVE factor leaves the set unchanged, and
    # gcd(u, v) divides w (w is an integer combination of u and v), so this is
    # the same hypothesis with the smallest coefficients -- worth doing purely
    # for the token budget: eight witnesses ship in every VC=3 trace.
    scale = math.gcd(abs(u), abs(v))
    return u // scale, v // scale, w // scale


def _affine_dependence(points: list[tuple[int, int]]) -> list[int]:
    """The cofactor null vector of [[x],[y],[1]] over four planar points.

    ``alpha_i = (-1)^i * det(the other three)`` satisfies ``sum alpha_i = 0``
    and ``sum alpha_i * p_i = 0`` (Laplace expansion of a determinant with a
    repeated row). ``alpha_i`` is twice the signed area of the triangle on the
    other three points, so ``alpha_i != 0`` for every i iff no three of the
    four points are collinear.
    """

    def _det3(a, b, c) -> int:
        return (a[0] * (b[1] - c[1]) - a[1] * (b[0] - c[0])
                + (b[0] * c[1] - b[1] * c[0]))

    return [(-1) ** i * _det3(*[p for k, p in enumerate(points) if k != i])
            for i in range(4)]


def _vc_instance(rng: random.Random):
    """(check, answer, surface) for one drawn hypothesis class."""

    cls = rng.choice(_VC_CLASSES)
    if cls == "threshold":
        x0 = Fraction(rng.randint(-4, 3))
        x1 = x0 + rng.randint(1, 4)
        labelings = [
            {"labels": [1], "witness": [_p(x0)]},
            {"labels": [0], "witness": [_p(x0 + 1)]},
        ]
        # The witnesses are t=x0 (labels x0 with 1) and t=x0+1 (labels it 0): one target per
        # question. Drawn offsets were a hidden choice (Q-DSL W3); the discarded draws keep
        # the stream, so every other value of the draw is unchanged.
        rng.randint(0, 2)
        rng.randint(1, 3)
        lower = [x0]
        upper = [x0, x1]
        pattern = [1, 0]  # a 1 at the smaller point forces a 1 at the larger
        note = f"H={{x>=t}}; S={_fs(x0)}; +{_fs(x1)}"
    elif cls == "interval":
        x0 = Fraction(rng.randint(-3, 2))
        x1 = x0 + rng.randint(1, 3)
        mid = (x0 + x1) / 2
        labelings = [
            {"labels": [0, 0], "witness": [_p(x1 + 1), _p(x1 + 2)]},
            {"labels": [1, 0], "witness": [_p(x0 - 1), _p(mid)]},
            {"labels": [0, 1], "witness": [_p(mid), _p(x1 + 1)]},
            {"labels": [1, 1], "witness": [_p(x0 - 1), _p(x1 + 1)]},
        ]
        extra = rng.choice([x0 - rng.randint(1, 3), (x0 + mid) / 2, x1 + rng.randint(1, 3)])
        lower = [x0, x1]
        upper = sorted([x0, x1, extra])
        pattern = [1, 0, 1]  # any interval covering the ends covers the middle
        note = f"H={{a<=x<=b}}; S={_fs(x0)},{_fs(x1)}; +{_fs(extra)}"
    else:  # halfplane
        while True:
            points = [(rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(4)]
            if len(set(points)) != 4:
                continue
            alpha = _affine_dependence(points)
            if any(a == 0 for a in alpha):  # some three of the four are collinear
                continue
            # The Radon weights are alpha_i / scale, so a large scale means a
            # line full of /11 fractions. Capping it keeps the VC=3 trace
            # inside the 512-token training window (it is the longest lane of
            # the three by ~100 tokens); ~28% of general-position quadruples
            # qualify, which still leaves the draw far wider than 600 samples
            # can exhaust.
            scale = sum(a for a in alpha if a > 0)
            if scale <= 10:
                break
        labelings = []
        for mask in range(8):
            subset = tuple(i for i in range(3) if mask >> i & 1)
            u, v, w = _halfplane_witness(points[:3], subset)
            labelings.append({
                "labels": [1 if u * x + v * y >= w else 0 for x, y in points[:3]],
                "witness": [_p(u), _p(v), _p(w)],
            })
        pos = [i for i, a in enumerate(alpha) if a > 0]
        neg = [i for i, a in enumerate(alpha) if a < 0]
        # The unrealizable pattern puts the 1s on the positive Radon side: a drawn side was a
        # hidden choice (Q-DSL W3). The discarded draw keeps the stream.
        rng.random()
        ones = pos
        pattern = [1 if i in ones else 0 for i in range(4)]
        lower = [(Fraction(x), Fraction(y)) for x, y in points[:3]]
        upper = [(Fraction(x), Fraction(y)) for x, y in points]
        note = ("H={ux+vy>=w}; S="
                + ",".join(f"({x},{y})" for x, y in points[:3])
                + f"; +({points[3][0]},{points[3][1]})")
    check = {
        "op": "vc_class_shatter",
        "class": cls,
        "shatter_points": [_p(x) for x in lower] if cls != "halfplane"
        else [[_p(x), _p(y)] for x, y in lower],
        "labelings": labelings,
        "upper_points": [_p(x) for x in upper] if cls != "halfplane"
        else [[_p(x), _p(y)] for x, y in upper],
        "impossible_pattern": pattern,
        "shatterable": False,
    }
    if cls == "halfplane":
        check["radon"] = {
            "pos": pos, "neg": neg,
            "pos_weights": [_p(Fraction(alpha[i], scale)) for i in pos],
            "neg_weights": [_p(Fraction(-alpha[i], scale)) for i in neg],
        }
    dimension = len(lower)
    return check, f"VC={dimension}", note


def _information78_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_information_" + stage.replace(".", "_")
    leaf = "L_inf"

    if stage == "78.1":  # Entropy/CE/KL/JS
        pick = rng.random()
        if pick < 0.4:  # dyadic entropy, exact
            probs = _dyadic_dist(rng)
            h = _entropy(probs)
            checks = [{"op": "entropy_dyadic", "probs": [_p(p) for p in probs], "H": _p(h)}]
            answer = f"H={_fs(h)}"
            # `=H` dropped: the distribution is the instance, H is the task.
            surface = f"H({','.join(_fs(p) for p in probs)})"
        elif pick < 0.7:  # cross-entropy: any p, dyadic q, full support
            q = _dyadic_dist(rng)
            p = _weights_dist(rng, len(q))
            h_pq = sum((-pi * _dyadic_log2(qi) for pi, qi in zip(p, q)), Fraction(0))
            checks = [{"op": "cross_entropy_dyadic", "p": [_p(x) for x in p],
                       "q": [_p(x) for x in q], "H_pq": _p(h_pq)}]
            answer = f"Hpq={_fs(h_pq)}"
            # Was the symbol COUNT and the answer. p and q are what H(p,q)
            # is computed from and neither was visible.
            surface = ("H(p,q), p=(" + ",".join(_fs(x) for x in p) + ")"
                       ", q=(" + ",".join(_fs(x) for x in q) + ")")
        else:  # KL support gate, both verdicts
            length = rng.randint(2, 4)
            p = _weights_dist(rng, length)
            if rng.random() < 0.5:  # support violation: KL infinite
                q_weights = [rng.randint(1, 4) for _ in range(length)]
                q_weights[rng.randrange(length)] = 0
                q_total = sum(q_weights)
                q = [Fraction(w, q_total) for w in q_weights]
            else:
                q = _weights_dist(rng, length)
            finite = all(qi != 0 for pi, qi in zip(p, q) if pi != 0)
            checks = [{"op": "kl_support_gate", "p": [_p(x) for x in p],
                       "q": [_p(x) for x in q], "finite": finite}]
            answer = "KL=finite" if finite else "KL=infinite"
            # `supp(p) subset supp(q): True` IS the verdict, restated as a
            # given. The gate the trace runs is exactly that containment.
            surface = ("KL(p||q), p=(" + ",".join(_fs(x) for x in p) + ")"
                       ", q=(" + ",".join(_fs(x) for x in q) + ")")

    elif stage == "78.2":  # Mutual Information Tables (mi_table_dyadic)
        # Capped at a 2x2 table (was up to 2x3): every derived-field line
        # (P_r, P_c, rho_ij, log2, products, sum) lists ALL cells on one line,
        # so a 3rd column adds a full extra term to six lines at once. Smaller
        # matrix, same fully-derived MI computation.
        joint, row_marg, col_marg, dyadic_part, symbolic, zero_cells = _mi_instance(rng)
        checks = [{"op": "mi_table_dyadic",
                   "joint": [[_p(c) for c in row] for row in joint],
                   "row_marg": [_p(m) for m in row_marg],
                   "col_marg": [_p(m) for m in col_marg],
                   "dyadic_part": _p(dyadic_part),
                   "symbolic_terms": symbolic,
                   "omitted_cells": zero_cells}]
        answer = f"dyadic={_fs(dyadic_part)}"
        # Trace-shape fix (2026-07-26): the renderer's zero/symbolic/dyadic
        # gate lines each fire iff that CATEGORY is non-empty, so an identical
        # "dyadic=X" surface across two draws with different category counts
        # rendered different verb sequences (Tier-1 violation). Disclose the
        # CATEGORY COUNTS (not the cell values, and not the label "dyadic="
        # verbatim -- kept as "dy=" so it cannot collide with the answer
        # string's own "dyadic=" prefix): that pins which gate lines fire
        # without restating the derivation's numbers or the MI value itself.
        # D-11 (2026-07-30): the counts pinned trace SHAPE but left the joint
        # table itself undisclosed, so the answer was not a function of the
        # question (12/72 repeated questions carried two answers) and every
        # derivation line worked from numbers the model could not see. State the
        # table. The counts are then redundant -- the table determines which
        # cells are zero, symbolic and dyadic, and each gate line now fires off
        # values the trace has already rendered.
        #
        # This is affordable only because `restate_surface=False` drops the
        # `given:` echo: stating the table in both places measured 521 tokens,
        # over the 512 ceiling. Disclosed once, in the question, it is 491 --
        # more headroom than the 501 the counts version needed.
        surface = "P=[" + ";".join(",".join(_fs(c) for c in row) for row in joint) + "]"

    elif stage == "78.3":  # Maximum Likelihood (likelihood_compare)
        k, n, candidates, likelihoods, argmax = _mle_instance(rng)
        checks = [{"op": "likelihood_compare", "k": k, "n": n,
                   "candidates": [_p(t) for t in candidates],
                   "likelihoods": [_p(v) for v in likelihoods],
                   "argmax": argmax}]
        answer = f"theta={_fs(candidates[argmax])}"
        # The argmax was stated outright. The candidate set has to be
        # disclosed instead -- an argmax over an unstated set is not a
        # function of the question at all.
        surface = (f"k={k}, n={n}, theta=["
                   + ",".join(_fs(t) for t in candidates) + "]")

    elif stage == "78.4":  # Bias-Variance (bias_variance_mse)
        # length fixed at 2 (was 2-3) and weights capped at 3 (was 5): a 3rd
        # support point adds a full extra term to both the E[T] and E[T^2]
        # product-sum lines at once, and larger weights only inflate the
        # shared denominator without adding derivation content.
        theta = Fraction(rng.randint(1, 6), rng.choice([1, 1, 2]))
        length = 2
        support = sorted(rng.sample(range(-2, 9), length))
        support_f = [Fraction(x) for x in support]
        probs = _weights_dist(rng, length, max_weight=3)
        mean = sum((p * x for p, x in zip(probs, support_f)), Fraction(0))
        second = sum((p * x * x for p, x in zip(probs, support_f)), Fraction(0))
        bias = mean - theta
        var = second - mean * mean
        mse = var + bias * bias
        checks = [{"op": "bias_variance_mse",
                   "theta_num": theta.numerator, "theta_den": theta.denominator,
                   "support": [_p(x) for x in support_f], "probs": [_p(x) for x in probs],
                   "mean": _p(mean), "bias": _p(bias), "var": _p(var), "mse": _p(mse)}]
        answer = f"mse={_fs(mse)}"
        # E[T], bias and var are the three quantities the trace DERIVES on its
        # way to mse=var+bias^2, so stating them left one addition between the
        # question and the answer and made the derivation lines above it
        # unreachable: theta and the (support, P) table were never disclosed.
        surface = (f"theta={_fs(theta)}, T on ["
                   + ",".join(_fs(x) for x in support_f) + "] with P=["
                   + ",".join(_fs(x) for x in probs) + "]")

    elif stage == "78.5":  # Regularized Risk (regularized_risk_argmin)
        lam = Fraction(rng.choice([1, 1, 2, 3]), rng.choice([1, 2, 4]))
        for _ in range(30):
            models = [{"loss": Fraction(rng.randint(0, 8), rng.choice([1, 1, 2])),
                       "norm2": Fraction(rng.randint(0, 9))}
                      for _ in range(rng.randint(2, 4))]
            objectives = [m["loss"] + lam * m["norm2"] for m in models]
            best = min(objectives)
            if objectives.count(best) == 1:
                break
        else:  # deterministic unique fallback
            models = [{"loss": Fraction(1), "norm2": Fraction(4)},
                      {"loss": Fraction(2), "norm2": Fraction(1)}]
            lam = Fraction(1, 2)
            objectives = [m["loss"] + lam * m["norm2"] for m in models]
        argmin = objectives.index(min(objectives))
        checks = [{"op": "regularized_risk_argmin", "lam": _p(lam),
                   "models": [{"loss": _p(m["loss"]), "norm2": _p(m["norm2"])} for m in models],
                   "objectives": [_p(o) for o in objectives], "argmin": argmin}]
        answer = f"model={argmin}"
        # Was `...argmin objective {value} at model {argmin}` -- the index IS
        # the answer, and the objective it minimises was handed over too, while
        # the (loss, |w|^2) table each objective is built from was not stated.
        surface = (f"lam={_fs(lam)}, models (loss,|w|^2)=["
                   + ",".join(f"({_fs(m['loss'])},{_fs(m['norm2'])})" for m in models)
                   + "]")

    elif stage == "78.6":  # Logistic Gradient Atoms (exact logit + gradient ratio)
        width = rng.randint(2, 3)
        weights = [rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]) for _ in range(width)]
        features = [rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]) for _ in range(width)]
        bias = rng.randint(-5, 5)
        z = sum(w * x for w, x in zip(weights, features)) + bias
        # Gradient atom: dL/dw_i = (sigma(z)-y)*x_i, so dL/dw1 : dL/dw2 = x1 : x2
        # (the symbolic residual cancels) -- certified as an exact cross product.
        g = math.gcd(features[0], features[1])
        checks = [
            # z = sum(w_i * x_i) + b, recomputed as an exact weighted sum.
            {"op": "sensitivity_percent", "exponents": list(weights) + [1],
             "deltas_pct": [_p(Fraction(x)) for x in features] + [_p(Fraction(bias))],
             "result_pct": _p(Fraction(z))},
            {"op": "ratio_equal", "a": features[0], "b": features[1],
             "c": features[0] // g, "d": features[1] // g},
        ]
        answer = f"z={z}"
        surface = (f"w={weights}, x={features}, b={bias}: "
                   f"grad ratio {features[0]}:{features[1]}")

    elif stage == "78.7":  # Calibration/Scoring (brier_calibration)
        # Fixed at 2 bins x 1 forecast each (was 2-3 bins x 1-3 forecasts):
        # the renderer's distinct-residual and per-bin lines list EVERY (p,y)
        # pair on one line, so bins x repeats compounds fast (up to 9
        # forecasts, 6 distinct pairs, before this fix). Bin-probability pool
        # kept at all 5 candidates so the certified brier value keeps its
        # spread.
        #
        # Trace-shape + leak fix (2026-07-26): this branch used to print
        # `brier={value}` as BOTH the surface and the answer -- a pure copy
        # (100% verbatim leak, measured). The fix is the standard one (71.4 /
        # 52.6.3 recipe): state the INPUT (the forecast pairs), let the
        # derivation produce the answer.
        #
        # The old design also carried a SEPARATE propriety-of-scoring-rule
        # comparison (q vs p2, drawn independently of the forecasts) whose
        # `argmin_p e(p)` result was rendered but never became the answer.
        # Promoting it to the answer (as the obvious-looking fix) does not
        # work: e(q) < e(p2) always by properness, so the "winner" is
        # ALWAYS q, and q would have to be disclosed as one of the two
        # candidates for the comparison's shape to be determined -- which
        # leaks the answer right back (the winner is drawn FROM the disclosed
        # pair). Rather than ship a comparison whose real content is
        # circular, or pay the extra tokens to disclose q/p2 for a value the
        # answer no longer uses, this block is dropped: the brier
        # computation is the whole task, cleanly. `brier_calibration`'s
        # oracle already accepts forecasts-only payloads (`expected_compare`
        # is optional there), so certification is unaffected.
        #
        # D-12 (2026-08-01), two defects on the same three lines.
        #
        # (1) INSTANCE SPACE. 5 probabilities taken 2 at a time x 2 outcomes
        #     each = 80 instances, every one of them seen inside 400 draws. The
        #     rendered line COUNT is fixed by the forecast count (2), not by
        #     which probabilities are drawn, so the pool widens by widening the
        #     probability grid alone -- no derivation line moves. Denominators
        #     stay in {3,4,5,8,10} so the Brier value keeps a two-to-four digit
        #     numerator over lcm(d1^2, d2^2)*2.
        # (2) TRACE SHAPE. `bins` was built in `bin_ps` order while the
        #     question printed the SHUFFLED forecast list, so the two draws
        #     ...[(1/2,1),(1/4,0)] from bin_ps=[1/2,1/4] and from bin_ps=
        #     [1/4,1/2] shared a byte-identical question and rendered their
        #     per-bin lines in opposite orders. Measured: 71 of the 80
        #     surfaces carried two different trace bodies -- a Tier-1
        #     contract violation (the question must fix the trace shape).
        #     Bins now follow the order the forecasts appear in, which IS the
        #     order the question states, so the shape is a function of the
        #     question again.
        prob_pool = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4),
                     Fraction(1, 5), Fraction(2, 5), Fraction(3, 5), Fraction(4, 5),
                     Fraction(1, 3), Fraction(2, 3),
                     Fraction(1, 10), Fraction(3, 10), Fraction(7, 10), Fraction(9, 10),
                     Fraction(1, 8), Fraction(3, 8), Fraction(5, 8), Fraction(7, 8))
        bin_ps = rng.sample(prob_pool, 2)
        forecasts: list[tuple[Fraction, int]] = []
        for p in bin_ps:
            forecasts.append((p, rng.randint(0, 1)))
        rng.shuffle(forecasts)
        sample_brier = sum(((p - y) ** 2 for p, y in forecasts), Fraction(0)) / len(forecasts)
        bin_order: list[Fraction] = []
        for p, _y in forecasts:  # first-appearance order == the order stated
            if p not in bin_order:
                bin_order.append(p)
        bins = [{"p": _p(p), "count": sum(1 for fp, _ in forecasts if fp == p),
                 "positives": sum(y for fp, y in forecasts if fp == p)}
                for p in bin_order]
        checks = [{"op": "brier_calibration",
                   "forecasts": [[_p(p), y] for p, y in forecasts],
                   "sample_brier": _p(sample_brier),
                   "bins": bins}]
        answer = f"brier={_fs(sample_brier)}"
        # Full forecast list disclosed (not the brier value): any two draws
        # with byte-identical questions now share identical (p,y) pairs, so
        # the derivation -- and its line count -- is forced, fixing the
        # Tier-1 shape collision alongside the leak.
        forecast_txt = ";".join(f"({_fs(p)},{y})" for p, y in forecasts)
        surface = f"forecasts (p,y)=[{forecast_txt}]"

    elif stage == "78.8":  # VC Dimension Lite (vc_class_shatter)
        # The hypothesis class is DRAWN, so the dimension is computed rather
        # than restated: this branch used to hardcode the interval class and
        # answered VC=2 on 200/200 draws. Both halves of the proof travel in
        # every payload (see _vc_instance): the lower-bound witnesses realise
        # all 2^d labelings of d points, the upper-bound half exhibits a
        # pattern on d+1 points that the class structurally cannot realize.
        check, answer, surface = _vc_instance(rng)
        checks = [check]

    else:  # 78.9 Info/Learning Assembly (MLE + cross-entropy identity) -- C3
        # Assembly bundles 3 checks (entropy + cross-entropy-identity +
        # likelihood_compare) so its floor is inherently higher than a
        # single-op stage. Capped at a 3-symbol dyadic dist (was up to 5) --
        # the identity forces the SAME dyadic terms to render TWICE
        # (entropy_dyadic then cross_entropy_dyadic), so pool size costs
        # double here -- and MLE to <=3 candidates / n<=4 trials (was 4
        # candidates / n<=8): n=8 over a denominator-8 theta makes theta^n
        # denominators up to 8^8, all listed on one line per candidate.
        # NOTE (reported upstream): max_len=2 is the only setting that fits
        # the token ceiling here, but a 2-symbol dyadic distribution is
        # mathematically forced to be (1/2,1/2) -- the only dyadic pair
        # (p,1-p) with both a power of 2 -- so H is CONSTANT at 1 on every
        # draw. max_len=3 (adds the one 3-symbol dyadic option, H in {1,1.5})
        # recovers real H variety but costs ~60-80 tokens (verified: 565-572,
        # over ceiling on ~50% of draws even with n capped at 3). Kept at
        # max_len=2 to hold the token gate; theta (from the MLE half) still
        # varies, so the answer is not fully constant, but H is -- a real
        # SNR loss disclosed rather than silently traded away.
        probs = _dyadic_dist(rng, max_len=2)
        h = _entropy(probs)
        # D-12 (2026-08-01): drawn from the enumerated space (see
        # `_enumerate_mle_instances`) rather than the two hand-written <=3-entry pools,
        # which were the stage's entire 24-instance space. The entropy half is
        # still constant at H=1 -- that is the token trade documented above and
        # it did not change here -- so the MLE half is where every bit of
        # instance variety in this stage now lives.
        k, n, candidates, likelihoods, argmax = _mle_enumerated(rng)
        checks = [
            {"op": "entropy_dyadic", "probs": [_p(p) for p in probs], "H": _p(h)},
            # Identity H(p, p) = H(p): both sides recomputed independently.
            {"op": "cross_entropy_dyadic", "p": [_p(p) for p in probs],
             "q": [_p(p) for p in probs], "H_pq": _p(h)},
            {"op": "likelihood_compare", "k": k, "n": n,
             "candidates": [_p(t) for t in candidates],
             "likelihoods": [_p(v) for v in likelihoods], "argmax": argmax},
        ]
        answer = f"H={_fs(h)};theta={_fs(candidates[argmax])}"
        # The surface WAS the answer, character for character, on 100% of
        # draws -- both certified values and nothing else (D-15). It is now the
        # two instances the three checks consume: the dyadic distribution and
        # the MLE trial. Paid for by dropping the `given:` echo, as 78.2 does
        # above; this stage sits ~10 tokens under the ceiling.
        # Same `theta=[...]` spelling as 78.3, which shares the MLE op: two
        # notations for one candidate set would be two things to learn.
        surface = ("p=(" + ",".join(_fs(x) for x in probs) + ")"
                   f", k={k}, n={n}, theta=["
                   + ",".join(_fs(t) for t in candidates) + "]")

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_ID_78, "surface": surface, "checks": checks,
    }
    if stage in {"78.2", "78.9"}:
        # The instance is disclosed in the question and must not be paid for a
        # second time in `given:`. See the surface comments above and
        # `verified_goal_breadth.generate`.
        data["restate_surface"] = False
    return family, answer, data


# ---------------------------------------------------------------------------
# Stage 79 -- Mathematical Modeling and Dimensional Reasoning
# ---------------------------------------------------------------------------

# 79.2's instance space (D-12, 2026-08-01). Enumerated rather than drawn as
# numerator/denominator so the pool size is exactly what the table says and the
# draw is uniform over it: 6 digits per part caps the rendered `k^e=value` line,
# and the oracle refuses |exponent| > 6 outright.
_SCALE_DIGIT_BOUND = 10**6


def _enumerate_scale_instances() -> tuple:
    factors = sorted({
        Fraction(p, q)
        for p in range(1, 13)
        for q in range(1, 13)
        if p != q
    })
    # Exponent 1 is excluded and that is a leak repair, not a range choice:
    # Q ~ x**1 answers `scale={factor}` to a question that opens
    # `x->{factor}x`, a verbatim copy on every draw. It was 1 of the 6
    # exponents the stage drew before and measured 4.2% of draws leaking; the
    # widened space would have carried the same lane at 6.2%. Exponent -1 stays
    # -- 1/factor is not the stated factor.
    return tuple(
        (exponent, factor)
        for factor in factors
        for exponent in (-6, -5, -4, -3, -2, -1, 2, 3, 4, 5, 6)
        if max((factor**exponent).numerator, (factor**exponent).denominator)
        <= _SCALE_DIGIT_BOUND
    )


_SCALE_INSTANCES = _enumerate_scale_instances()

# Integer exponent 4-vectors over (M, L, T, Theta).
_DIMS = {
    "mass": [1, 0, 0, 0],
    "length": [0, 1, 0, 0],
    "time": [0, 0, 1, 0],
    "temperature": [0, 0, 0, 1],
    "area": [0, 2, 0, 0],
    "volume": [0, 3, 0, 0],
    "velocity": [0, 1, -1, 0],
    "acceleration": [0, 1, -2, 0],
    "force": [1, 1, -2, 0],
    "energy": [1, 2, -2, 0],
    "power": [1, 2, -3, 0],
    "pressure": [1, -1, -2, 0],
    "density": [1, -3, 0, 0],
    "flow": [0, 3, -1, 0],
}


def _dim_sum(vectors: list[list[int]]) -> list[int]:
    return [sum(v[axis] for v in vectors) for axis in range(4)]


_ZERO_DIM = [0, 0, 0, 0]

# Neutral group symbols for 79.3. That stage states every operand's dimension
# vector outright, so the NAME must carry no information: drawing both operands
# from one pool in every lane is what stops a symbol becoming a lane marker
# (D-16 -- `tau` occurred only in the dimensionless lane and so announced it).
_GROUP_SYMBOLS = ("theta", "tau", "phi", "psi", "chi", "xi", "eta", "zeta",
                  "sigma", "omega", "kappa", "rho")

# Every named dimension, its inverse, and the dimensionless vector. The
# inverses are in the pool so that a negative exponent is not by itself
# evidence of the `q*q^-1` lane, and the zero vector is in it so that
# `[0,0,0,0]` shows up on both sides of both verdicts.
_DIM_POOL: list[list[int]] = [list(_ZERO_DIM)]
for _vector in _DIMS.values():
    for _candidate in (list(_vector), [-axis for axis in _vector]):
        if _candidate not in _DIM_POOL:
            _DIM_POOL.append(_candidate)


def _dim_txt(vector: list[int]) -> str:
    return "[" + ",".join(str(axis) for axis in vector) + "]"


def _modeling79_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_modeling_" + stage.replace(".", "_")
    leaf = "L_mod"

    if stage == "79.1":  # Units and Consistency (dim_vector_check + unit_product)
        names = list(_DIMS)
        if rng.random() < 0.55:
            name = rng.choice(names)
            terms = [_DIMS[name]] * rng.randint(2, 3)
            valid = True
            answer = "consistent"
            add_surface = f"{name}+{name}"
        else:
            a, b = rng.sample(names, 2)
            terms = [_DIMS[a], _DIMS[b]]
            valid = _DIMS[a] == _DIMS[b]  # False: distinct named dims differ
            answer = "inconsistent"
            add_surface = f"{a}+{b}"
        f1, f2 = rng.sample(names, 2)
        product = _dim_sum([_DIMS[f1], _DIMS[f2]])
        checks = [
            {"op": "dim_vector_check", "mode": "add", "terms": [list(t) for t in terms],
             "valid": valid},
            {"op": "unit_product", "factors": [list(_DIMS[f1]), list(_DIMS[f2])],
             "result": product},
        ]
        # `valid`/`invalid` was the verdict and `-> {product}` was the second
        # check's result. Both are what the dimension arithmetic below
        # produces; the named quantities are the instance.
        surface = f"{add_surface}; {f1}*{f2}"

    elif stage == "79.2":  # Rate/Flow/Scale Laws (scale_power_law)
        # D-12 (2026-08-01). 6 exponents x 8 distinct factors = 48 instances,
        # saturated at 400 draws. The renderer emits two lines whatever the
        # numbers are (`Q(kx)/Q(x)=k^e` then `k^e=value`), so the space widens
        # by widening the grid: every reduced p/q with p,q <= 12 -- shrinking
        # factors (p<q) included, which the old numerator/denominator draw could
        # never produce -- and every exponent in the oracle's -6..6 window
        # (`_ops_information._scale_power_law`) whose result still prints in at
        # most 6 digits per part.
        exponent, factor = rng.choice(_SCALE_INSTANCES)
        result = factor**exponent
        checks = [{"op": "scale_power_law", "exponent": exponent,
                   "factor": _p(factor), "result": _p(result)}]
        answer = f"scale={_fs(result)}"
        surface = f"x->{_fs(factor)}x, Q~x^{exponent}"

    elif stage == "79.3":  # Nondimensionalization (dim_vector_check reuse)
        # ONE surface schema for every lane (D-16, repaired 2026-08-01). The
        # three lanes used to be DESCRIBED differently: `flow * flow^-1` (and no
        # dimension vectors at all, so the trace read them out of a table the
        # question never showed), `theta + tau, [theta]=[tau]=[0,0,0,0]`, and
        # `theta + <named quantity>, [theta]=[0,0,0,0]`. So `*` always meant
        # dimensionless and the symbol `tau` occurred in no other lane -- the
        # verdict was readable from vocabulary and the whole stage was 29
        # distinct instances wide.
        #
        # Every lane now states both operands AND both dimension vectors, and
        # the operator is drawn independently of the verdict, so resolving it
        # means summing the stated exponents (mul) or comparing them (add).
        sym_a, sym_b = rng.sample(_GROUP_SYMBOLS, 2)
        dimensionless = rng.random() < 0.5
        if rng.random() < 0.5:  # multiplicative group: exponents add
            vec_a = list(rng.choice(_DIM_POOL))
            if dimensionless:
                vec_b = [-axis for axis in vec_a]
            else:
                vec_b = list(rng.choice([
                    candidate for candidate in _DIM_POOL
                    if _dim_sum([vec_a, candidate]) != _ZERO_DIM
                ]))
            product = _dim_sum([vec_a, vec_b])
            checks = [{"op": "dim_vector_check", "mode": "mul",
                       "terms": [vec_a, vec_b], "result": product}]
            answer = "dimensionless" if product == _ZERO_DIM else "not_dimensionless"
            operator = "*"
        else:  # additive group: a sum is dimensionless only if both terms are
            if dimensionless:
                vec_a, vec_b = list(_ZERO_DIM), list(_ZERO_DIM)
            else:
                vec_a, vec_b = (list(v) for v in rng.sample(_DIM_POOL, 2))
            checks = [{"op": "dim_vector_check", "mode": "add",
                       "terms": [vec_a, vec_b], "valid": vec_a == vec_b}]
            answer = "dimensionless" if vec_a == vec_b else "not_dimensionless"
            operator = "+"
        surface = (f"{sym_a} {operator} {sym_b}, [{sym_a}]={_dim_txt(vec_a)}, "
                   f"[{sym_b}]={_dim_txt(vec_b)}")

    elif stage == "79.4":  # Conservation Equations (balance_eval)
        in_rate = Fraction(rng.randint(1, 12), rng.choice([1, 1, 2]))
        out_coef = Fraction(rng.randint(1, 5), rng.choice([1, 2, 4]))
        state = Fraction(rng.randint(0, 10))
        net = in_rate - out_coef * state
        checks = [{"op": "balance_eval", "in_rate": _p(in_rate), "out_coef": _p(out_coef),
                   "state": _p(state), "net": _p(net)}]
        answer = f"net={_fs(net)}"
        surface = f"dS/dt = {_fs(in_rate)} - {_fs(out_coef)}*{_fs(state)}"

    elif stage == "79.5":  # Equilibrium/Balance (balance_eval at net=0 + unit ledger)
        m = Fraction(rng.randint(1, 9), rng.choice([1, 1, 2]))
        g = rng.choice([Fraction(10), Fraction(98, 10)])
        k = Fraction(rng.randint(1, 9), rng.choice([1, 2]))
        x_eq = m * g / k  # kx = mg exactly at equilibrium
        checks = [
            {"op": "balance_eval", "in_rate": _p(m * g), "out_coef": _p(k),
             "state": _p(x_eq), "net": _p(Fraction(0))},
            # Unit ledger: [k]*[x] = [M,0,-2,0]+[0,1,0,0] = force.
            {"op": "dim_vector_check", "mode": "mul",
             "terms": [[1, 0, -2, 0], [0, 1, 0, 0]], "result": [1, 1, -2, 0]},
        ]
        answer = f"x={_fs(x_eq)}"
        surface = f"kx=mg: {_fs(k)}*x = {_fs(m)}*{_fs(g)}"

    elif stage == "79.6":  # Parameter Sensitivity (sensitivity_percent)
        width = rng.randint(2, 3)
        exponents = [rng.choice([-3, -2, -1, 1, 2, 3]) for _ in range(width)]
        deltas = [Fraction(rng.randint(-5, 5), 100) for _ in range(width)]
        result = sum((e * d for e, d in zip(exponents, deltas)), Fraction(0))
        checks = [{"op": "sensitivity_percent", "exponents": exponents,
                   "deltas_pct": [_p(d) for d in deltas], "result_pct": _p(result)}]
        answer = f"delta={_fs(result)}"
        surface = f"exponents {exponents}, shifts {[_fs(d) for d in deltas]}"

    elif stage == "79.7":  # Model Selection (model_fit_inverse_square)
        constant = rng.choice([20, 40, 60, 80, 90, 100, 120, 144, 160, 200])
        radii = rng.sample([1, 2, 3, 4, 5, 8, 10], 3)
        data_rows = []
        for r in radii:
            intensity = Fraction(constant, r * r)
            data_rows.append([r, intensity.numerator if intensity.denominator == 1
                              else _p(intensity)])
        predict_r = rng.choice([r for r in (2, 4, 5, 6, 8, 10, 12) if r not in radii])
        predict = Fraction(constant, predict_r * predict_r)
        checks = [{"op": "model_fit_inverse_square", "data": data_rows, "C": constant,
                   "predict_r": predict_r,
                   "predict_num": predict.numerator, "predict_den": predict.denominator}]
        answer = f"I={_fs(predict)}"
        # C was the fitted constant the trace DERIVES from the table, and the
        # table itself was never shown -- so the fit lines had no data and the
        # prediction was one division away from a given.
        surface = ("(r,I)=[" + ",".join(f"({r},{_fs(Fraction(constant, r * r))})" for r in radii)
                   + f"]; predict r={predict_r}")

    else:  # 79.8 Modeling Assembly (balance + nondim + sensitivity + scale) -- C3
        in_rate = Fraction(rng.randint(2, 12))
        out_coef = Fraction(rng.randint(1, 4), rng.choice([1, 2]))
        state = Fraction(rng.randint(1, 8))
        net = in_rate - out_coef * state
        exponents = [rng.choice([-2, -1, 1, 2]), rng.choice([-2, -1, 1, 2])]
        deltas = [Fraction(rng.randint(-4, 4), 100) for _ in range(2)]
        sens = sum((e * d for e, d in zip(exponents, deltas)), Fraction(0))
        exponent = rng.choice([2, 3, -2])
        factor = Fraction(rng.choice([2, 3, 10]))
        scale = factor**exponent
        name = rng.choice(list(_DIMS))
        checks = [
            {"op": "balance_eval", "in_rate": _p(in_rate), "out_coef": _p(out_coef),
             "state": _p(state), "net": _p(net)},
            {"op": "dim_vector_check", "mode": "mul",
             "terms": [list(_DIMS[name]), [-v for v in _DIMS[name]]],
             "result": [0, 0, 0, 0]},
            {"op": "sensitivity_percent", "exponents": exponents,
             "deltas_pct": [_p(d) for d in deltas], "result_pct": _p(sens)},
            {"op": "scale_power_law", "exponent": exponent, "factor": _p(factor),
             "result": _p(scale)},
        ]
        answer = f"net={_fs(net)};scale={_fs(scale)}"
        # Both halves of the answer were stated outright, along with the other
        # two checks' results, and none of the four instances were. Now the
        # reverse: the four instances, no results.
        surface = (f"dS/dt={_fs(in_rate)}-{_fs(out_coef)}*{_fs(state)}; {name}*{name}^-1; "
                   f"exponents {exponents}, shifts {[_fs(d) for d in deltas]}; "
                   f"x->{_fs(factor)}x, Q~x^{exponent}")

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_ID_79, "surface": surface, "checks": checks,
    }
    if stage == "79.8":
        # Four checks means four instances to disclose, and disclosing them
        # twice measured 557 tokens against the 512 ceiling -- 363/2000 draws
        # losing or clipping the answer block. Once, in the question, is what
        # the contract asks for; the `given:` echo is what it does not.
        data["restate_surface"] = False
    return family, answer, data


# ---------------------------------------------------------------------------
# Stage 80 -- Measure/Integration and Probability Bridge Lite
# ---------------------------------------------------------------------------

_ATOM_IDS = ("a", "b", "c", "d", "e")


def _atoms(rng: random.Random, count: int, bound: int = 6,
           dens: tuple[int, ...] = (1, 1, 2)) -> dict[str, Fraction]:
    return {
        _ATOM_IDS[i]: Fraction(rng.randint(0 if rng.random() < 0.15 else 1, bound),
                               rng.choice(dens))
        for i in range(count)
    }


def _mu_surface(atoms: dict[str, Fraction]) -> str:
    """``mu: a=3, b=5/2`` -- the atom measures the question must disclose.

    Every band-80 derivation enumerates the atoms one by one, so a question that
    does not name them leaves those lines underdetermined: the model cannot know
    that atom `b` weighs 5/2 rather than 2, and the trace's own `eval:` line is
    the first place the number appears. Stating them is what makes the answer a
    consequence of the question rather than a copy of it (D-15).
    """
    return "mu: " + ", ".join(f"{a}={_fs(m)}" for a, m in atoms.items())


def _f_surface(f_map: dict[str, Fraction]) -> str:
    return "f: " + ", ".join(f"{a}={_fs(v)}" for a, v in f_map.items())


def _set_surface(ids) -> str:
    return "{" + ",".join(ids) + "}"


def _surface_poly(coeffs: list[Fraction], var: str = "x") -> str:
    """``3-2x`` -- ascending-order polynomial in ASCII, for question surfaces.

    Deliberately NOT the trace renderers in ``verified_goal_steps_c3``: those
    emit U+2212 and superscript powers because a trace line is canonical
    notation, whereas the question is prose the spinner will vary. Keeping the
    two apart is the natural-language/trace-DSL split, not duplication.
    """
    parts: list[str] = []
    for power, coefficient in enumerate(coeffs):
        if coefficient == 0:
            continue
        if power == 0:
            body = _fs(abs(coefficient))
        else:
            symbol = var if power == 1 else f"{var}^{power}"
            body = symbol if abs(coefficient) == 1 else f"{_fs(abs(coefficient))}{symbol}"
        sign = "-" if coefficient < 0 else ("+" if parts else "")
        parts.append(sign + body)
    return "".join(parts) if parts else "0"


def _density_window(lo: Fraction, hi: Fraction, rng: random.Random) -> tuple[Fraction, Fraction]:
    """Quarter-aligned sub-interval of the support: the P(W) query window.

    Drawn in EVERY 80.5 lane, including the two rejection lanes that never get
    as far as using it, so that the presence of a window in the question cannot
    tell the model which lane it is looking at before it has integrated g.
    """
    quarter = (hi - lo) / 4
    window_lo = lo + quarter * rng.randint(0, 2)
    return window_lo, window_lo + quarter * rng.randint(1, 2)


def _window_surface(window: tuple[Fraction, Fraction]) -> str:
    return f"[{_fs(window[0])},{_fs(window[1])}]"


def _quadratic_nonneg_on(coeffs: list[Fraction], lo: Fraction, hi: Fraction) -> bool:
    """Mirror of the oracle's endpoint + interior-vertex decision (deg <= 2)."""

    if _poly_eval(coeffs, lo) < 0 or _poly_eval(coeffs, hi) < 0:
        return False
    degree = 0
    for power, coefficient in enumerate(coeffs):
        if coefficient != 0:
            degree = power
    if degree == 2 and coeffs[2] > 0:
        vertex = -coeffs[1] / (2 * coeffs[2])
        if lo < vertex < hi and _poly_eval(coeffs, vertex) < 0:
            return False
    return True


def _emit_bound(value: Fraction) -> int | list[int]:
    return value.numerator if value.denominator == 1 else _p(value)


def _simple_integral_instance(rng: random.Random, max_atoms: int = 4, f_bound: int = 6,
                                atom_bound: int = 6, dens: tuple[int, ...] = (1, 1, 2)):
    """(atoms, f_map, integral, total) with positive total mass.

    ``dens`` is the denominator pool for both μ and f. 80.8 passes ``(1,)``:
    it bundles three checks under the 512 ceiling, and a halved μ propagates a
    denominator into every enumeration line of all three at once.
    """

    while True:
        atoms = _atoms(rng, rng.randint(2, max_atoms), bound=atom_bound, dens=dens)
        total = sum(atoms.values())
        if total > 0:
            break
    f_map = {atom: Fraction(rng.randint(-3, f_bound), rng.choice(dens)) for atom in atoms}
    integral = sum((f_map[a] * atoms[a] for a in atoms), Fraction(0))
    return atoms, f_map, integral, total


def _measure80_data(stage: str, title: str, case_name: str, rng: random.Random):
    family = "verified_measure_" + stage.replace(".", "_")
    leaf = "L_mea"
    restate_surface = True

    if stage == "80.1":  # Finite Measures/Additivity (finite_additivity)
        atoms = _atoms(rng, rng.randint(3, 5))
        ids = list(atoms)
        if rng.random() < 0.5:  # disjoint split
            cut = rng.randint(1, len(ids) - 1)
            set_a, set_b = ids[:cut], ids[cut:]
        else:  # overlapping pair
            set_a = ids[: rng.randint(2, len(ids) - 1)]
            set_b = ids[len(set_a) - 1:]
        disjoint = not (set(set_a) & set(set_b))
        mu_union = sum((atoms[a] for a in set(set_a) | set(set_b)), Fraction(0))
        mu_sum = (sum((atoms[a] for a in set_a), Fraction(0))
                  + sum((atoms[a] for a in set_b), Fraction(0)))
        checks = [{"op": "finite_additivity",
                   "atoms": [[a, _p(atoms[a])] for a in ids],
                   "A": list(set_a), "B": list(set_b), "disjoint": disjoint,
                   "mu_union": _p(mu_union), "mu_sum": _p(mu_sum)}]
        answer = f"mu={_fs(mu_union)}"
        # Was `...: mu(AuB)={mu_union}, mu(A)+mu(B)={mu_sum}` -- the answer, and
        # the comparison the stage exists to make, both handed over, while the
        # atom measures the derivation enumerates were never stated at all.
        # `disjoint=` went with them: whether A∩B=∅ is the gate line's
        # conclusion, not an input.
        surface = f"{_mu_surface(atoms)}; A={_set_surface(set_a)}, B={_set_surface(set_b)}"

    elif stage == "80.2":  # Simple Functions (simple_integral, no normalization)
        atoms, f_map, integral, _total = _simple_integral_instance(rng)
        checks = [{"op": "simple_integral",
                   "atoms_mu": [[a, _p(atoms[a])] for a in atoms],
                   "f_table": [[a, _p(f_map[a])] for a in atoms],
                   "integral": _p(integral)}]
        answer = f"I={_fs(integral)}"
        # Was `sum f*mu over N atoms = {integral}`: the answer, with neither mu
        # nor f disclosed, so the only path from question to answer was the copy.
        surface = f"{_mu_surface(atoms)}; {_f_surface(f_map)}"

    elif stage == "80.3":  # Expectation as Integral (simple_integral + mass bridge)
        atoms, f_map, integral, total = _simple_integral_instance(rng)
        expectation = integral / total
        checks = [{"op": "simple_integral",
                   "atoms_mu": [[a, _p(atoms[a])] for a in atoms],
                   "f_table": [[a, _p(f_map[a])] for a in atoms],
                   "integral": _p(integral), "total_mass": _p(total),
                   "P_norm": _p(expectation)}]
        answer = f"E={_fs(expectation)}"
        # Same instance as 80.2, one further step: E[X]=∫X dμ÷μ(Ω). The surface
        # used to state ∫X dμ, μ(Ω) AND E[X] -- i.e. both operands and the
        # result, leaving nothing between the question and the answer. The two
        # operands are themselves what the first three trace lines derive.
        surface = f"{_mu_surface(atoms)}; {_f_surface(f_map)}"

    elif stage == "80.4":  # CDF/Survival (cdf_survival)
        length = rng.randint(3, 4)
        support = sorted(rng.sample(range(-2, 9), length))
        probs = _weights_dist(rng, length)
        if rng.random() < 0.5:  # t on a support point: boundary mass matters
            t = Fraction(rng.choice(support))
        else:
            i = rng.randrange(length - 1)
            t = Fraction(support[i] + support[i + 1], 2)
        entries = [(Fraction(x), p) for x, p in zip(support, probs)]
        f_t = sum((p for x, p in entries if x <= t), Fraction(0))
        p_gt = sum((p for x, p in entries if x > t), Fraction(0))
        p_ge = sum((p for x, p in entries if x >= t), Fraction(0))
        checks = [{"op": "cdf_survival",
                   "support_probs": [[_p(x), _p(p)] for x, p in entries],
                   "t": _p(t), "F_t": _p(f_t), "P_gt": _p(p_gt), "P_ge": _p(p_ge)}]
        answer = f"F={_fs(f_t)}"
        # Was `t={t}: P>t={p_gt}, P>=t={p_ge}` -- two of the three quantities the
        # stage computes, one of which gives F(t)=1−P(X>t) by inspection, and
        # the support/mass table the trace enumerates was absent entirely.
        surface = ("support (x,P): " + ", ".join(f"({_fs(x)},{_fs(p)})" for x, p in entries)
                   + f"; t={_fs(t)}")

    elif stage == "80.5":  # Density Normalization (poly_density_normalize)
        # All three lanes state the SAME shape of surface -- g, its support, and
        # the query window -- because which lane an instance falls into is a
        # consequence of g, not a hidden draw: ∫g=0 and c·g<0 are both decided
        # by the trace's own gate lines. Announcing the outcome in the question
        # ("no c exists", "not a density", "c=1/12") is what D-15 flagged, and
        # it also made the three lanes distinguishable before any work was done.
        if rng.random() < 0.25:  # zero-mass rejection: int_0^h (h - 2x) dx = 0
            h = rng.randint(1, 4)
            sign = rng.choice([1, -1])
            coeffs = [sign * h, -2 * sign]
            checks = [{"op": "poly_density_normalize", "poly_c_coeffs": coeffs,
                       "lo": 0, "hi": h, "c_exists": False}]
            answer = "no_c"
            window = _density_window(Fraction(0), Fraction(h), rng)
            surface = (f"g(x)={_surface_poly([Fraction(v) for v in coeffs])} "
                       f"on [0,{h}], window {_window_surface(window)}")
        else:
            lo = Fraction(0)
            h = rng.randint(1, 4)
            hi = Fraction(h)
            g = rng.choice([
                [Fraction(1)],                                # uniform
                [Fraction(0), Fraction(1)],                   # linear ramp
                [Fraction(rng.randint(1, 3)), Fraction(1)],   # shifted ramp
                [Fraction(0), Fraction(0), Fraction(1)],      # quadratic
                [Fraction(-1), Fraction(1)],                  # sign change: nonneg False family
            ])
            mass = _poly_integrate(g, lo, hi)
            if mass == 0:  # [-1,1] on [0,2] integrates to 0; nudge the support
                hi = Fraction(h + 1)
                mass = _poly_integrate(g, lo, hi)
            c = 1 / mass
            nonneg = _quadratic_nonneg_on([c * coefficient for coefficient in g], lo, hi)
            base = {"op": "poly_density_normalize",
                    "poly_c_coeffs": _emit_poly(g),
                    "lo": _emit_bound(lo), "hi": _emit_bound(hi),
                    "c_num": c.numerator, "c_den": c.denominator,
                    "nonneg_on_support": nonneg}
            window = _density_window(lo, hi, rng)
            if not nonneg:
                # c*g takes negative values on the support, so it is NOT a
                # density and "P[a,b]" is not a probability. This lane used to
                # report one anyway: 15 of 600 samples emitted a NEGATIVE
                # probability (`P[0,1]=-1/8`) while the trace's own gate line
                # had already derived `f<0 ⇒ ¬(f≥0)`. The trace disproved the
                # premise and then computed with it.
                #
                # The nonnegativity requirement is half the definition of a
                # density, so failing it is a rejection, exactly like the
                # zero-mass lane above. No probability is claimed.
                checks = [base]
                answer = "no_density"
                surface = (f"g(x)={_surface_poly(g)} on [{_fs(lo)},{_fs(hi)}], "
                           f"window {_window_surface(window)}")
            else:
                prob_lo, prob_hi = window
                prob = c * _poly_integrate(g, prob_lo, prob_hi)
                checks = [base | {
                    "prob_lo": _emit_bound(prob_lo), "prob_hi": _emit_bound(prob_hi),
                    "prob_num": prob.numerator, "prob_den": prob.denominator}]
                answer = f"c={_fs(c)}"
                surface = (f"g(x)={_surface_poly(g)} on [{_fs(lo)},{_fs(hi)}], "
                           f"window {_window_surface(window)}")

    elif stage == "80.6":  # Affine Change of Variable (affine_change_of_var)
        h = rng.randint(1, 4)
        lo, hi = Fraction(0), Fraction(h)
        fx = rng.choice([
            [Fraction(1, h)],                        # uniform density
            [Fraction(0), Fraction(2, h * h)],       # normalized linear ramp
        ])
        a = Fraction(rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([1, 1, 2]))
        b = Fraction(rng.randint(-3, 3))
        inner = [-b / a, 1 / a]  # (y - b)/a as a polynomial in y

        def poly_mul(left: list[Fraction], right: list[Fraction]) -> list[Fraction]:
            out = [Fraction(0)] * (len(left) + len(right) - 1)
            for i, ci in enumerate(left):
                for j, cj in enumerate(right):
                    out[i + j] += ci * cj
            return out

        composed = [Fraction(0)]
        for coefficient in reversed(fx):
            composed = poly_mul(composed, inner)
            composed[0] += coefficient
        fy = [coefficient / abs(a) for coefficient in composed]
        image = sorted([a * lo + b, a * hi + b])
        checks = [{"op": "affine_change_of_var", "fX_coeffs": _emit_poly(fx),
                   "support": [_emit_bound(lo), _emit_bound(hi)],
                   "a": _p(a), "b": _p(b), "fY_coeffs": _emit_poly(fy),
                   "image": [_emit_bound(image[0]), _emit_bound(image[1])]}]
        answer = f"image={_fs(image[0])}..{_fs(image[1])}"
        surface = (f"Y={_fs(a)}X{'+' if b >= 0 else ''}{_fs(b)} on [0,{h}]: "
                   # `1/{_fs(abs(a))}` printed the reciprocal UNEVALUATED, so a
                   # fractional `a` gave `jacobian 1/1/2` -- which reads
                   # left-to-right as (1/1)/2 = 1/2 while the value is 2. Not a
                   # style nit: the surface is interpolated into the visible
                   # question, so the stage stated a number it did not mean, on
                   # ~33% of draws. The Jacobian of Y=aX+b IS 1/|a|; render the
                   # computed value.
                   f"image [{_fs(image[0])},{_fs(image[1])}], "
                   f"jacobian {_fs(1 / abs(a))}")

    elif stage == "80.7":  # Total Expectation (total_expectation)
        length = rng.randint(2, 4)
        weights = _weights_dist(rng, length)
        values = [Fraction(rng.randint(-4, 12), rng.choice([1, 1, 2])) for _ in range(length)]
        total = sum((p * e for p, e in zip(weights, values)), Fraction(0))
        checks = [{"op": "total_expectation",
                   "parts": [{"p": _p(p), "e": _p(e)} for p, e in zip(weights, values)],
                   "total": _p(total)}]
        answer = f"E={_fs(total)}"
        # Was `{length}-part partition: E[X]={total}` -- the part count and the
        # answer, and not one of the (P(B_i), E[X|B_i]) pairs the tower law
        # actually consumes. The pairs ARE the instance; the part count is
        # implied by listing them.
        surface = "parts (P,E[X|B]): " + ", ".join(
            f"({_fs(p)},{_fs(e)})" for p, e in zip(weights, values))

    else:  # 80.8 Measure/Probability Assembly (measure -> P -> E) -- C3
        # Assembly bundles 3 checks (finite_additivity + simple_integral +
        # total_expectation). Atom count capped at 2 (was 2-4) and f/atom
        # values held to {0,1} (was up to 6): each atom adds a term to every
        # enumeration line across BOTH the additivity and integral checks at
        # once.
        #
        # RESOLVED 2026-07-31. This carried a note that the assembly's floor was
        # ~514 tokens -- 2 over the ceiling, clipping 17/3000 draws' answer block
        # -- and that the floor was STRUCTURAL, having moved 611->518->514 across
        # every numeric bound tried down to 1. The conclusion was right and the
        # search was in the wrong place: the overflow was not in the mathematics
        # but in the envelope, which spent four lines naming the generator
        # (`family=verified_measure_80_8` on given:/goal:/case:/prove_leaf:).
        # Three of those are gone; worst case is now 505/2000 draws with the
        # goal: line stating real objectives. Nothing numeric here changed.
        #
        # The answer leak that sat here is fixed too (D-15, 2026-07-31). The
        # surface was literally `E[X]={expectation}` -- the certified answer,
        # interpolated into the visible question, with NONE of the three checks'
        # inputs disclosed. Every derivation line below was therefore
        # underdetermined and the only question->answer path was the copy.
        #
        # Stating all three instances costs tokens this stage does not have at
        # 505/512, so it pays for them by dropping the `given:` echo
        # (`restate_surface=False`, the same trade 78.2 made under D-11): the
        # data is disclosed once, in the question, where the contract needs it.
        # Integer μ and f (dens=(1,)) buy ~46 tokens back -- a halved μ puts a
        # denominator into every enumeration line of all three checks at once --
        # and the bounds spend them on answer spread instead: at
        # atom_bound=1/f_bound=1 the whole stage has 9 possible answers with a
        # 20% mode, which is the guessability defect arriving to replace the
        # leak. 3/6 measures 89 answers, 7% mode, worst case 503/512.
        # 2026-09-04: the total_expectation renderer now shows every operation
        # (unreduced products, terms over a common denominator, unreduced
        # numerator sum) and that put this assembly at 516 tokens on 8/3000
        # draws. The instance is keyed by trace shape instead of shrunk: 80.8
        # draws only instances whose conditional products p_i·e_i already
        # share a denominator, so its expectation sum has no conversion link.
        # The conversion step itself is 80.7's job. Measured over the same
        # 3000 draws: 1684 qualify, worst 503 tokens, 61 distinct answers,
        # modal 0.10 (was 89 / 0.06). With two atoms the weights μ_i/μ(Ω)
        # always share a denominator, so the weight gate has no conversion
        # either.
        while True:
            atoms, f_map, integral, total = _simple_integral_instance(
                rng, max_atoms=2, f_bound=6, atom_bound=3, dens=(1,))
            ids = list(atoms)
            products = [atoms[a] / total * f_map[a] for a in ids]
            if len({value.denominator for value in products}) == 1:
                break
        cut = rng.randint(1, len(ids) - 1)
        set_a, set_b = ids[:cut], ids[cut:]
        mu_union = sum(atoms.values())
        expectation = integral / total
        # The partition IS the atom split, so the tower law recomputes the same
        # E[X] the integral produced and the assembly actually assembles.
        #
        # It used to draw p_i and E[X∣B_i] from thin air, unrelated to the
        # measure above it, and the trace then ended on a SECOND quantity also
        # written `E[X]` (7/3) that was not the answer (−3/4). While the answer
        # was copyable out of the question that ambiguity cost nothing; with the
        # copy gone it would have been the next reason this stage cannot be
        # learned. This is the same "assembly ritual with no assembly" the
        # header rules on for 24.14/28.9 -- P(B_i)=μ(B_i)/μ(Ω) and
        # E[X∣B_i]=f(B_i) make it a real cross-check, and cost nothing in the
        # question because both are already disclosed.
        parts_w = [atoms[a] / total for a in ids]
        parts_e = [f_map[a] for a in ids]
        # Σ(μ_i/M)·f_i = (Σf_i·μ_i)/M = integral/total, so `grand` and
        # `expectation` are the same number by construction; the oracle
        # recomputes both independently from the payload.
        grand = sum((p * e for p, e in zip(parts_w, parts_e)), Fraction(0))
        checks = [
            {"op": "finite_additivity", "atoms": [[a, _p(atoms[a])] for a in ids],
             "A": list(set_a), "B": list(set_b), "disjoint": True,
             "mu_union": _p(mu_union), "mu_sum": _p(mu_union)},
            {"op": "simple_integral", "atoms_mu": [[a, _p(atoms[a])] for a in ids],
             "f_table": [[a, _p(f_map[a])] for a in ids],
             "integral": _p(integral), "total_mass": _p(total), "P_norm": _p(expectation)},
            {"op": "total_expectation",
             "parts": [{"p": _p(p), "e": _p(e)} for p, e in zip(parts_w, parts_e)],
             "total": _p(grand)},
        ]
        answer = f"E={_fs(expectation)}"
        surface = (f"{_mu_surface(atoms)}; {_f_surface(f_map)}; "
                   f"A={_set_surface(set_a)}, B={_set_surface(set_b)}, "
                   f"partition by atom")
        restate_surface = False

    data = {
        "family": family, "case": case_name, "substage": stage, "answer": answer,
        "certifies_leaf": leaf, "check_id": _CHECK_ID_80, "surface": surface, "checks": checks,
    }
    if not restate_surface:
        data["restate_surface"] = False
    return family, answer, data


register_root(77, _numerical77_data)
register_root(78, _information78_data)
register_root(79, _modeling79_data)
register_root(80, _measure80_data)
