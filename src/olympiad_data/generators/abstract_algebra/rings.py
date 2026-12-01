"""Stage 39 finite ring / field / polynomial generators (teens-band grammar).

Rewritten 2026-07-19 (band_C/F38-40-abstract-algebra.md). Sampled carriers and
polynomials, real computation traces, cert_payload verifier data. 39.6/39.7
sample prime/composite ~50/50 with zero-divisor / non-unit witnesses; 39.2 is a
characteristic lane (kills the old constant "ring" axiom answer); 39.16 is a
GENUINE 2-leaf assembly (ideal leaf + quotient-order leaf).
"""

from __future__ import annotations

import base64
import json
import random
from dataclasses import dataclass
from math import gcd
from typing import Callable, Optional

import olympiad_data.generators.trace_ops_assembly  # noqa: F401
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import Trace
from olympiad_data.generators.trace_ops_assembly import append_two_leaf
from olympiad_data.mathlib import polynomials_mod as poly

__all__: list[str] = []

_EDGE_WEIGHT = 0.15

# 39.11 streams long division: 3 header lines, 1 inverse line, 2 lines per
# quotient coefficient (deg f - deg g + 1 of them, at most 3), 2 rw lines, the
# q·g expansion, check, gate, answer = 11 + 2·3 = 17 at the largest instance.
# Mirrored in tests/generators/_line_budgets.py.
_POLY_DIV_LINE_BUDGET = 17


def _payload(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _set(values) -> str:
    """Render set notation. MUST deduplicate — see ``groups._set`` for the full
    rationale (39.6's ``{k}·j mod {n}∈…`` line is one of the two sites that fed
    it a raw multiset). Kept byte-identical with ``groups._set`` and with the
    oracle's independent copy."""
    return "{" + ",".join(str(v) for v in sorted(set(values))) + "}"


def _ct(coeffs) -> str:
    return "(" + ",".join(str(c) for c in coeffs) + ")"


def _spin(q_core, surface, title, lane, rng):
    """Compose the visible question from a DATA-FREE ``q_core`` plus ``surface``.

    2026-08-01 (D-2). See ``groups._spin`` for the full rationale and the
    band-wide measurement; this file is where the defect was originally
    confirmed. 39.14 was the worst stage in bands 38/39/40: mean question 101
    tokens of which the mapping table accounted for 32, printed once by
    ``q_core`` and again by ``surface``.

    The contract is: **``q_core`` states the TASK, ``surface`` states the
    INSTANCE.** No builder below may interpolate ``n``, ``p``, a subset, a map
    table or a polynomial into ``q_core``."""
    subject = title[:1].lower() + title[1:]
    variants = [
        f"{q_core} Data: {surface}.",
        f"{title}. {q_core} Given {surface}.",
        f"Work the finite case. {q_core} Setup: {surface}.",
        f"{q_core} Here {surface}.",
        f"Compute exactly. {q_core} Values: {surface}.",
        f"Task ({subject}): {q_core} Data: {surface}.",
        f"{q_core} Use the stated data: {surface}.",
        f"Finite ring task. {q_core} Inputs: {surface}.",
    ]
    if lane == "edge":
        variants += [f"Edge case — {q_core} Check: {surface}.", f"Boundary {subject}: {q_core} Data: {surface}."]
    return rng.choice(variants)


# --------------------------------------------------------------------------
# independent helpers (generator copy)
# --------------------------------------------------------------------------
def _units(n):
    return [k for k in range(1, n) if gcd(k, n) == 1]


def _is_prime(n):
    return n >= 2 and all(n % k for k in range(2, int(n ** 0.5) + 1))


def _field_witness(n):
    return next(k for k in range(2, n) if gcd(k, n) != 1)


# --------------------------------------------------------------------------
# field/not-field draw (shared with 40.11's field-refutation lane, which is
# always a not-field draw -- see ``_draw_composite_n``)
# --------------------------------------------------------------------------
_FIELD_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19)
# The smallest-non-unit witness formula (``_field_witness``) is deterministic
# and MUST stay deterministic: the certification oracle
# (certification/oracles/abstract_algebra.py:_field_witness) recomputes the
# same "smallest k with gcd(k,n)!=1" formula independently and the two must
# agree byte-for-byte. A naive small-even-heavy composite pool (4,6,8,9,10,12)
# gives witness=2 in 5/6 draws, collapsing not_field onto one string. Splitting
# the composite pool across witness classes keeps the formula identical while
# spreading the answer over {2,3,5,7} instead.
_COMPOSITE_WITNESS_2 = (4, 6, 8, 10, 12, 14)
_COMPOSITE_WITNESS_3 = (9, 15, 21, 27, 33)
_COMPOSITE_WITNESS_5 = (25, 35, 55)
_COMPOSITE_WITNESS_7 = (49,)


def _draw_composite_n(rng):
    """A composite modulus whose smallest-non-unit witness is spread across
    {2, 3, 5, 7} (28/30/24/18) instead of collapsing onto 2."""
    r = rng.random()
    if r < 0.28:
        return rng.choice(_COMPOSITE_WITNESS_2)
    if r < 0.58:
        return rng.choice(_COMPOSITE_WITNESS_3)
    if r < 0.82:
        return rng.choice(_COMPOSITE_WITNESS_5)
    return rng.choice(_COMPOSITE_WITNESS_7)


def _domain_witness(n):
    for a in range(2, n):
        for b in range(2, n):
            if (a * b) % n == 0:
                return a, b
    return None


def _multiples_ideal(n, d):
    return sorted({(d * k) % n for k in range(n)})


def _is_ideal(n, subset):
    I = sorted(set(x % n for x in subset))
    if 0 not in I:
        return False
    Iset = set(I)
    for a in I:
        for b in I:
            if (a + b) % n not in Iset:
                return False
        if (-a) % n not in Iset:
            return False
        for r in range(n):
            if (r * a) % n not in Iset:
                return False
    return True


def _bad_subset(n, rng):
    for _ in range(40):
        k = rng.randint(2, n - 1)
        S = sorted({0, k})
        if not _is_ideal(n, S):
            return S
    return [0, 2] if not _is_ideal(n, [0, 2]) else [0, 1]


def _rand_poly(rng, deg, p, monic_ok=True):
    coeffs = [rng.randrange(p) for _ in range(deg)]
    lead = rng.randint(1, p - 1)
    return tuple(coeffs + [lead])


# --------------------------------------------------------------------------
# builders
# --------------------------------------------------------------------------
def _b_ring_op(lane, rng):  # 39.1
    n = rng.randint(5, 15)
    a, b = rng.randint(0, n - 1), rng.randint(0, n - 1)
    pr = a * b
    ans = str(pr % n)
    surface = f"Z_{n}, a={a}, b={b}"
    data = {"family": "ring_op", "n": n, "a": a, "b": b}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, ·, a={a}, b={b}").goal(f"{a}·{b} in Z_{n}").route("ring_mul")
        t.eval(f"{a}·{b}={pr}")
        t.rw(f"{pr} mod {n}={pr % n}")
        t.check(f"0≤{pr % n}<{n} ✓")
        return t.answer(ans).build()

    return "Compute the product a·b in the stated ring.", surface, ans, data, steps


def _b_characteristic(lane, rng):  # 39.2
    n = rng.randint(2, 15)
    ans = f"char={n}"
    surface = f"Z_{n}"
    data = {"family": "characteristic", "n": n}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}").goal(f"char(Z_{n})").route("characteristic")
        t.eval(f"{n}·1={n}≡0 mod {n}")
        t.check(f"least k>0: k·1≡0 is {n} ✓")
        return t.answer(ans).build()

    return "Find the characteristic of the stated ring.", surface, ans, data, steps


def _b_zn_arith(lane, rng):  # 39.3
    n = rng.randint(6, 15)
    a, b = rng.randint(1, n - 1), rng.randint(1, n - 1)
    s, pr = (a + b), (a * b)
    ans = f"sum={s % n};product={pr % n}"
    surface = f"Z_{n}, a={a}, b={b}"
    data = {"family": "zn_arithmetic", "n": n, "a": a, "b": b}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, a={a}, b={b}").goal("sum, product").route("zn_arith")
        t.eval(f"{a}+{b}={s}≡{s % n} mod {n}")
        t.eval(f"{a}·{b}={pr}≡{pr % n} mod {n}")
        t.check(f"0≤{s % n},{pr % n}<{n} ✓")
        return t.answer(ans).build()

    return "Compute the sum and the product of a and b.", surface, ans, data, steps


def _b_units(lane, rng):  # 39.4
    n = rng.randint(6, 15)
    us = _units(n)
    ans = _set(us)
    surface = f"Z_{n}"
    data = {"family": "units", "n": n}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}").goal("units").route("units")
        t.eval(f"gcd(k,{n})=1 ← k∈{_set(us)}")
        u = us[1] if len(us) > 1 else us[0]
        uinv = next(v for v in us if (u * v) % n == 1)
        t.check(f"{u}·{uinv}={u * uinv}≡1 mod {n} ✓")
        return t.answer(ans).build()

    return "List the units of the stated ring.", surface, ans, data, steps


def _b_zero_div_nilp(lane, rng):  # 39.5
    n = rng.choice([4, 6, 8, 9, 10, 12, 15, 16])
    zd = [a for a in range(1, n) if any((a * b) % n == 0 for b in range(1, n))]
    nil = [a for a in range(n) if any(pow(a, k, n) == 0 for k in range(1, n + 1))]
    ans = f"zero_divisors={_set(zd)};nilpotents={_set(nil)}"
    surface = f"Z_{n}"
    data = {"family": "zero_div_nilp", "n": n}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}").goal("zero divisors, nilpotents").route("zero_div_nilp")
        t.eval(f"a·b≡0 ← a∈{_set(zd)}")
        t.eval(f"a^k≡0 ← a∈{_set(nil)}")
        t.check(f"0∉ zero_divisors ✓")
        return t.answer(ans).build()

    return "List the zero divisors and the nilpotents of the stated ring.", surface, ans, data, steps


def _b_field(lane, rng):  # 39.6
    # 2026-11-06 (maintainer ruling 4, W-GFIX39): the answer is the verdict only. The
    # old `not_field:witness=k` named the least non-unit k >= 2, a rule the
    # question never states, while 273/400 draws have a second non-unit. The
    # witness stays in the trace (the `wit:` line below), where the procedure
    # fixes it; only the answer target shrank. With two labels left, the draw is
    # outcome-first at one half each (it was 3/10 field, so `not_field` was the
    # modal answer on 287/400 draws).
    n = rng.choice(_FIELD_PRIMES) if rng.random() < 0.5 else _draw_composite_n(rng)
    is_field = _is_prime(n)
    ans = "field" if is_field else "not_field"
    surface = f"Z_{n}"
    data = {"family": "field_test", "n": n}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}").goal("field?").route("field_test")
        if is_field:
            t.use("prime", f"{n} prime → every nonzero is a unit")
            t.check(f"|units|={n}−1={n - 1} ✓")
        else:
            k = _field_witness(n)
            g = gcd(k, n)
            t.wit(f"gcd({k},{n})={g}≠1 → {k} has no inverse")
            others = _set((k * j) % n for j in range(n))
            t.eval(f"{k}·j mod {n}∈{others} ∌1")
            t.check(f"{k}·{k}={k * k}≡{(k * k) % n} mod {n} ✓")
        return t.answer(ans).build()

    return "Is the stated ring a field?", surface, ans, data, steps


def _b_domain(lane, rng):  # 39.7
    n = rng.choice([2, 3, 5, 7, 11, 13]) if rng.random() < 0.5 else rng.choice([4, 6, 8, 9, 10, 12, 15])
    wit = _domain_witness(n)
    is_domain = wit is None
    # 2026-11-06 (maintainer ruling 4, W-GFIX39): the verdict only. The witness pair
    # (the lexicographically least a·b ≡ 0, a rule the question does not state;
    # 177/400 draws have a second pair) stays in the trace's `wit:` line.
    ans = "domain" if is_domain else "not_domain"
    surface = f"Z_{n}"
    data = {"family": "domain_test", "n": n}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}").goal("integral domain?").route("domain_test")
        if is_domain:
            t.use("prime", f"{n} prime → no zero divisors")
            t.check(f"ab≡0 → a≡0 ∨ b≡0 mod {n} ✓")
        else:
            a, b = wit
            t.wit(f"{a}·{b}={a * b}≡0 mod {n}, {a}≠0, {b}≠0")
            t.check(f"{a * b} mod {n}=0 ✓")
        return t.answer(ans).build()

    return "Is the stated ring an integral domain?", surface, ans, data, steps


def _b_ideal(lane, rng):  # 39.8
    n = rng.randint(6, 12)
    # Outcome-first at one half each (it was 6/10 positive; 256/400 `ideal`).
    positive = rng.random() >= 0.5
    if positive:
        d = rng.choice([d for d in range(2, n) if n % d == 0] or [1])
        S = _multiples_ideal(n, d)
    else:
        S = _bad_subset(n, rng)
    is_ideal = _is_ideal(n, S)
    # 2026-11-06 (maintainer ruling 4, W-GFIX39): the verdict only. The 2026-07-20
    # CollapseFix appended `;|S|=…,n=…`, fields the question does not ask for
    # (400/400 draws), with n a copy of the stated Z_n. Shared with 40.8.
    ans = "ideal" if is_ideal else "not_ideal"
    surface = f"Z_{n}, S={_set(S)}"
    data = {"family": "ideal_test", "n": n, "subset": S}

    # 2026-08-01 (D-1): the disclosed test both branches run first. `g` is the
    # smallest non-zero member of S and `(g)` the principal ideal it generates;
    # S⊴Z_n iff S=(g). Rendered in BOTH branches so the branch point is visible
    # instead of resting on an unrendered O(n·|S|) absorption scan.
    g_elt = S[1] if len(S) > 1 else 0
    prin = _multiples_ideal(n, g_elt) if g_elt else [0]

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, S={_set(S)}").goal("S ideal?").route("ideal_test")
        t.eval(f"g=min(S∖{{0}})={g_elt}, ({g_elt})={_set(prin)}")
        if is_ideal:
            # 2026-08-01 (D-1). The 2026-07-19 lane rendered
            # `eval: r·a mod n∈S ∀r ✓` -- a universal over all n multipliers
            # with not one product computed -- followed by
            # `check: "additive subgroup + absorption ✓"`, a constant English
            # string carrying zero instance content. Nothing on either line
            # was checkable from the question, so the affirmative verdict had
            # to be guessed. (Measured 2026-08-01: read as a mathematical
            # claim rather than as rendered text, `r·a∈S ∀r` is false on
            # 0/1594 of the builder's own negatives -- so unlike 38.13/39.14
            # this lane was not reward-hackable; it was unreadable.) Replaced
            # with the 39.6 shape: verify g∣n, cite the principal-ideal
            # theorem, and check S=(g), which fails on 100% of the negatives.
            t.gate(f"{n} mod {g_elt}=0 → {g_elt}∣{n} ✓")
            t.use("principal_ideal", f"{g_elt}∣{n} → ({g_elt})⊴Z_{n}")
            t.check(f"S=({g_elt}) ✓")
        else:
            Sset = set(S)
            witness = None
            for a in S:
                for b in S:
                    if (a + b) % n not in Sset:
                        witness = ("add", a, b, (a + b) % n)
                        break
                if witness:
                    break
            if witness is None:
                for r in range(n):
                    for a in S:
                        if (r * a) % n not in Sset:
                            witness = ("mul", r, a, (r * a) % n)
                            break
                    if witness:
                        break
            kind, x, y, z = witness
            op = "+" if kind == "add" else "·"
            t.eval(f"{x}{op}{y}={x + y if kind == 'add' else x * y}≡{z} mod {n}")
            t.wit(f"{z}∉S")
            t.check(f"{z}∉{_set(S)} ✓")
        return t.answer(ans).build()

    return "Is S an ideal of the stated ring?", surface, ans, data, steps


def _b_quotient_ring(lane, rng):  # 39.9
    n = rng.randint(6, 12)
    d = rng.choice([d for d in range(2, n) if n % d == 0] or [1])
    I = _multiples_ideal(n, d)
    order = n // len(I)
    ans = f"order={order}"
    surface = f"Z_{n}, I={_set(I)}"
    data = {"family": "quotient_ring_order", "n": n, "ideal": I}

    def steps(qs):
        t = Trace(qs).given(f"Z_{n}, I={_set(I)}").goal(f"|Z_{n}/I|").route("quotient_ring")
        t.eval(f"|I|={len(I)}")
        t.eval(f"order={n}/{len(I)}={order}")
        t.check(f"{order}×{len(I)}={n} ✓")
        return t.answer(ans).build()

    return "Find the order of the quotient ring R/I.", surface, ans, data, steps


def _b_poly_add_mul(lane, rng):  # 39.10
    p = rng.choice([2, 3, 5, 7])
    f = _rand_poly(rng, rng.choice([1, 2]), p)
    g = _rand_poly(rng, rng.choice([1, 2]), p)
    ssum = poly.add(f, g, p)
    sprod = poly.mul(f, g, p)
    fsum, fprod = poly.format_poly(ssum, p), poly.format_poly(sprod, p)
    ans = f"sum={fsum};product={fprod}"
    surface = f"F_{p}, f={_ct(f)}, g={_ct(g)}"
    data = {"family": "poly_add_mul", "p": p, "f": list(f), "g": list(g)}

    def steps(qs):
        t = Trace(qs).given(f"F_{p}, f={_ct(f)}, g={_ct(g)}").goal("f+g, f·g").route("poly_arith")
        t.eval(f"f+g={_ct(ssum)} mod {p}")
        t.rw(f"→ {fsum}")
        t.eval(f"f·g={_ct(sprod)} mod {p}")
        t.rw(f"→ {fprod}")
        t.check(f"deg(f·g)={poly.degree(f, p)}+{poly.degree(g, p)}={poly.degree(sprod, p)} ✓")
        return t.answer(ans).build()

    return "Add and multiply the polynomials f and g (low-endian coeffs).", surface, ans, data, steps


def _monomial_times_g(coeff: int, shift: int) -> str:
    """``3x^2·g`` / ``5x·g`` / ``2·g``. The coefficient is always printed, even
    when it is 0 or 1, so every ``sub:`` line of 39.11 has the same shape."""
    if shift == 0:
        return f"{coeff}·g"
    if shift == 1:
        return f"{coeff}x·g"
    return f"{coeff}x^{shift}·g"


def _b_poly_div(lane, rng):  # 39.11
    """Long division streamed one quotient coefficient per step.

    2026-09-01. The trace used to print the whole quotient on one ``eval:``
    line, low-endian. With g linear that quotient is a 2- or 3-step recurrence
    (invert lead(g), then each coefficient from the one above it), and
    low-endian order put the LAST computed coefficient FIRST -- the model had to
    finish the entire chain in hidden state before emitting a single token, and
    the ``check:`` merely restated f. Now: the inverse is shown once, each
    degree gets an ``eval:`` (the coefficient) and a ``sub:`` (the running
    remainder, fixed width, raw products then their reduction), and the check
    multiplies q·g out term by term. Step count is fixed by (deg f, deg g),
    both stated in the question, so the trace SHAPE is question-determined
    (``poly.long_division`` keeps zero-lead steps for exactly this reason).
    """
    p = rng.choice([2, 3, 5, 7])
    g = _rand_poly(rng, 1, p)
    q0 = _rand_poly(rng, rng.choice([1, 2]), p)
    r0 = (rng.randrange(p),)
    f = poly.add(poly.mul(q0, g, p), r0, p)
    div = poly.long_division(f, g, p)
    fq, fr = poly.format_poly(div.quotient, p), poly.format_poly(div.remainder, p)
    ans = f"q={fq};r={fr}"
    surface = f"F_{p}, f={_ct(f)}, g={_ct(g)}"
    data = {"family": "poly_division", "p": p, "f": list(f), "g": list(g)}

    def steps(qs):
        t = Trace(qs, max_lines=_POLY_DIV_LINE_BUDGET)
        t.given(f"F_{p}, f={_ct(f)}, g={_ct(g)}").goal("f=qg+r").route("poly_div")
        t.eval(
            f"lead(g)={div.lead_g}, inv({div.lead_g})={div.lead_g_inv} "
            f"[{div.lead_g}·{div.lead_g_inv}={div.lead_g * div.lead_g_inv}≡1]"
        )
        deg_g = poly.degree(g, p)
        for s in div.steps:
            t.eval(f"deg {s.shift + deg_g}: q_{s.shift}={s.lead}·{div.lead_g_inv}={s.lead * div.lead_g_inv}≡{s.coeff}")
            # The left operand of the subtraction is the previous line's `r=`
            # (or f, on the first step) and is NOT restated: at deg f = 3 the
            # restatement alone put every draw over the 512 ceiling (worst 550).
            t.sub(
                f"{_monomial_times_g(s.coeff, s.shift)}={_ct(s.raw_subtractor)}≡{_ct(s.subtractor)}"
                f" → r={_ct(s.remainder_after)}"
            )
        t.rw(f"q={_ct(div.quotient_padded)} → {fq}")
        t.rw(f"r={_ct(div.remainder)} → {fr}")
        terms = poly.convolution_terms(div.quotient, g)
        raw_sums = tuple(sum(term) for term in terms)
        prod = poly.mul(div.quotient, g, p)
        prod_padded = prod + (0,) * (len(f) - len(prod))
        term_text = "(" + ",".join("+".join(str(v) for v in term) for term in terms) + ")"
        t.eval(f"q·g={_ct(div.quotient)}·{_ct(g)}={term_text}={_ct(raw_sums)}≡{_ct(prod_padded)}")
        recomposed = poly.add(prod, div.remainder, p)
        t.check(f"q·g+r={_ct(prod_padded)}+{_ct(div.remainder)}≡{_ct(recomposed)}=f ✓")
        t.gate(f"deg r={poly.degree(div.remainder, p)}<deg g={deg_g} ✓")
        return t.answer(ans).build()

    return "Divide f by g (low-endian coeffs).", surface, ans, data, steps


def _b_poly_irreducible(lane, rng):  # 39.12
    p = rng.choice([2, 3, 5])
    deg = rng.choice([2, 3])
    # Outcome-first at one half each: a uniform polynomial of degree 2-3 over
    # F_2/F_3/F_5 is reducible on 282/400 draws, so the verdict is drawn first
    # and f is redrawn until it has it (every (p, deg) has both kinds).
    want_irreducible = rng.random() < 0.5
    f = _rand_poly(rng, deg, p)
    while poly.is_irreducible(f, p) != want_irreducible:
        f = _rand_poly(rng, deg, p)
    roots = [x for x in range(p) if poly.evaluate(f, x, p) == 0]
    irr = poly.is_irreducible(f, p)
    # 2026-11-06 (maintainer ruling 4, W-GFIX39): the verdict only. The 2026-07-20
    # CollapseFix appended `;deg=…,p=…`, fields the question does not ask for
    # (400/400 draws), with p a copy of the stated F_p. The verdict word
    # `reducible` is a substring of the question's `irreducible`; which word is
    # the answer is still decided by the roots the trace evaluates.
    ans = "irreducible" if irr else "reducible"
    surface = f"F_{p}, f={_ct(f)}"
    data = {"family": "poly_irreducible", "p": p, "f": list(f)}

    def steps(qs):
        t = Trace(qs).given(f"F_{p}, f={_ct(f)}").goal("irreducible?").route("irreducible")
        evals = ", ".join(f"f({x})={poly.evaluate(f, x, p)}" for x in range(p))
        t.eval(evals)
        if irr:
            t.use("root_test", f"deg={deg}≤3, no root in F_{p} → irreducible")
            t.check(f"∄x: f(x)=0 mod {p} ✓")
        else:
            x0 = roots[0]
            t.wit(f"f({x0})=0 → (x−{x0}) divides f")
            t.check(f"root {x0}∈F_{p} ✓")
        return t.answer(ans).build()

    return "Is the polynomial f irreducible over the stated field (low-endian coeffs)?", surface, ans, data, steps


_QUOT_MODULI = {2: (1, 1, 1), 3: (1, 0, 1), 5: (3, 0, 1)}  # x^2+x+1/F2, x^2+1/F3, x^2+3/F5


def _b_quotient_field(lane, rng):  # 39.13
    # p in {2,3} gives a 4- or 9-element field: most products are 0/1/x, so
    # the LAST number printed in "a=..., b=..." coincides with the product
    # far too often (last_number strategy scored 50%). Weighting p=5 (a
    # 25-element field) heavier breaks that coincidence without touching the
    # multiply-then-reduce math (x^2+3 is irreducible mod 5, verified by
    # ``poly.quotient_multiply``'s own irreducibility guard).
    p = rng.choice((2, 3)) if rng.random() < 0.35 else 5
    mod = _QUOT_MODULI[p]
    elems = [(c0, c1) for c1 in range(p) for c0 in range(p)]
    a = rng.choice(elems)
    b = rng.choice(elems)
    prod = poly.quotient_multiply(a, b, mod, p)
    fa, fb, fp = poly.format_poly(a, p), poly.format_poly(b, p), poly.format_poly(prod, p)
    ans = fp
    modstr = poly.format_poly(mod, p)
    surface = f"F_{p}[x]/({modstr}), a={_ct(a)}, b={_ct(b)}"
    data = {"family": "quotient_field_mul", "p": p, "a": list(a), "b": list(b), "modulus": list(mod)}

    def steps(qs):
        t = Trace(qs).given(f"F_{p}[x]/({modstr}), a={_ct(a)}, b={_ct(b)}").goal("a·b").route("quotient_mul")
        raw = poly.mul(a, b, p)
        t.eval(f"a·b={_ct(raw)} mod {p}")
        t.rw(f"mod ({modstr}) → {_ct(prod)}")
        t.check(f"{_ct(prod)}→{fp} ✓")
        return t.answer(ans).build()

    return "Multiply a and b in the stated quotient field (low-endian coeffs).", surface, ans, data, steps


def _set_list(m) -> str:
    return "[" + ",".join(str(v) for v in m) + "]"


def _b_ring_hom(lane, rng):  # 39.14
    # 2026-07-26: widened from the original 5 pairs so the `;|dom|=,|cod|=`
    # CollapseFix below (see comment) has more than 10 combinations to spread
    # across -- 5 pairs x 2 verdicts tops out at 10 distinct answer strings,
    # short of the >=15-distinct bar the repo already applies to a formerly-
    # binary stage (test_shortcut_38_47.py::test_formerly_binary_stages_
    # escaped_the_pigeonhole, added for 42.2). All pairs keep d|n (required
    # for x mod d to be well-defined on Z_n).
    n, d = rng.choice([
        (6, 3), (9, 3), (12, 3), (12, 4), (15, 3), (15, 5), (8, 4), (16, 4),
        (10, 5), (20, 4), (20, 5), (18, 3), (18, 6), (21, 7), (24, 4), (24, 8),
    ])
    # 2026-07-26 CollapseFix: the bare "homomorphism"/"not_homomorphism" was
    # only 2 possible strings (pigeonhole guarantees >=50% modal share) AND a
    # leak -- "Is f:Z_n->Z_d ... a ring homomorphism?" contains the literal
    # word "homomorphism", so the affirmative answer is a 100% substring
    # match with zero regard for the map. Widened to carry the domain/
    # codomain orders, mirroring the sibling group-side fix already applied
    # at 38.13's hom_test (and 39.8/39.12): the certification oracle
    # (certification/oracles/abstract_algebra.py, `ring_hom_test`) is updated
    # in lockstep below so it still recomputes independently.
    positive = rng.random() < 0.5
    m = [x % d for x in range(n)]
    if not positive:
        for _ in range(60):
            i, j = rng.randrange(n), rng.randrange(n)
            if m[i] != m[j]:
                m2 = list(m)
                m2[i], m2[j] = m2[j], m2[i]
                if any(m2[(a + b) % n] != (m2[a] + m2[b]) % d or m2[(a * b) % n] != (m2[a] * m2[b]) % d
                       for a in range(n) for b in range(n)):
                    m = m2
                    break

    def is_ring_hom(mp):
        return all(mp[(a + b) % n] == (mp[a] + mp[b]) % d and mp[(a * b) % n] == (mp[a] * mp[b]) % d
                   for a in range(n) for b in range(n))
    hom = is_ring_hom(m)
    # 2026-11-06 (maintainer ruling 4, W-GFIX39): the verdict only; this supersedes
    # the 2026-07-26 CollapseFix described above. `|dom|=n,|cod|=d` are the n and
    # d the question states in `f:Z_n→Z_d` (400/400 draws), fields it does not
    # ask for. The draw is already one half each.
    ans = "homomorphism" if hom else "not_homomorphism"
    surface = f"f:Z_{n}→Z_{d}, f={_set_list(m)}"
    data = {"family": "ring_hom_test", "n": n, "d": d, "map": m}

    # 2026-08-01 (D-1): the disclosed test both branches run first. Every pair
    # in the pool has d∣n, so the canonical reduction x↦x mod d exists and is a
    # ring hom; `D` is where the GIVEN f departs from it. Positive draws are
    # exactly f=x mod d and negative draws always transpose two images, so D=∅
    # iff the answer is affirmative. Rendering D dissolves the magic jump the
    # 2026-07-29 audit flagged: picking `eval` vs `wit` at line 4 previously
    # required an O(n²) scan (576 pairs for Z_24) that appeared nowhere.
    diff = [x for x in range(n) if m[x] != x % d]
    diff_txt = "∅" if not diff else "{" + ";".join(str(x) for x in diff) + "}"

    def steps(qs):
        t = Trace(qs).given(f"f:Z_{n}→Z_{d}, f={_set_list(m)}").goal("ring hom?").route("ring_hom_test")
        t.gate(f"{n} mod {d}=0 → {d}∣{n} ✓")
        t.eval(f"D={{x: f(x)≠x mod {d}}}={diff_txt}")
        if hom:
            # 2026-08-01 (D-1). The 2026-07-26 lane spot-checked the single
            # pair (1,1) and concluded both ring laws over all n² pairs.
            # (1,1) is the weakest available probe: f(1·1)=f(1)·f(1) reduces
            # to f(1)=f(1)², true whenever f(1)∈{0,1}. Re-measured 2026-08-01
            # by replaying the builder's own negative-draw loop:
            # 1416/1991 = 71.1% of the NON-homomorphisms it emits still pass
            # both (1,1) checks (Z_24→Z_4 85.1%, Z_24→Z_8 81.9%), confirming
            # the 71.9% recorded in the 07-29 repair queue. Replaced with the
            # 39.6 shape: cite the theorem that MAKES the claim true and check
            # its hypothesis. D≠∅ on 100% of the negatives.
            t.use("quotient_map", f"({d})⊴Z_{n} → x↦x mod {d}")
            t.check(f"D=∅ → f=x mod {d} ✓")
        else:
            found = None
            for a in range(n):
                for b in range(n):
                    if m[(a + b) % n] != (m[a] + m[b]) % d:
                        found = ("+", a, b, m[(a + b) % n], (m[a] + m[b]) % d)
                        break
                    if m[(a * b) % n] != (m[a] * m[b]) % d:
                        found = ("·", a, b, m[(a * b) % n], (m[a] * m[b]) % d)
                        break
                if found:
                    break
            op, a, b, lhs, rhs = found
            t.wit(f"f({a}{op}{b})={lhs}≠{rhs}=f({a}){op}f({b})")
            t.check(f"{lhs}≠{rhs} ✓")
        return t.answer(ans).build()

    return "Is the stated map f a ring homomorphism?", surface, ans, data, steps


def _b_ring_kernel_image(lane, rng):  # 39.15
    n, d = rng.choice([(6, 3), (12, 3), (12, 4), (8, 4), (10, 5)])
    ker = [x for x in range(n) if x % d == 0]
    im = sorted({x % d for x in range(n)})
    ans = f"kernel={_set(ker)};image={_set(im)}"
    surface = f"f:Z_{n}→Z_{d}, f(x)=x mod {d}"
    data = {"family": "ring_kernel_image", "n": n, "d": d}

    def steps(qs):
        t = Trace(qs).given(f"f:Z_{n}→Z_{d}, f(x)=x mod {d}").goal("ker f, im f").route("ring_kernel_image")
        t.eval(f"f(x)=0 ← x∈{_set(ker)}")
        t.eval(f"im f={_set(im)}")
        t.check(f"f({d})={d % d}, f({d + 1})={(d + 1) % d} ✓")
        return t.answer(ans).build()

    return "Enumerate ker(f) and im(f) for the stated ring map.", surface, ans, data, steps


def _b_assembly(lane, rng):  # 39.16 genuine 2-leaf
    n = rng.randint(6, 12)
    d = rng.choice([d for d in range(2, n) if n % d == 0] or [1])
    I = _multiples_ideal(n, d)
    order = n // len(I)
    ans = f"order={order}"
    surface = f"Z_{n}, I={_set(I)}"
    data = {"family": "ring_assembly", "n": n, "ideal": I,
            "l1": "L_ideal", "c1": "ring_ideal", "l2": "L_quot", "c2": "ring_quotient"}

    def steps(qs):
        t = Trace(qs, max_lines=11).given(f"Z_{n}, I={_set(I)}").goal(f"|Z_{n}/I|").route("assembly")
        return append_two_leaf(
            t,
            "L_ideal", f"I=({d}) absorbs: r·I⊆I ✓",
            "L_quot", f"order={n}/{len(I)}={order}",
            "ring_ideal", "ring_quotient",
            ans,
        )

    return "Assemble the ideal and quotient-order leaves to give |R/I|.", surface, ans, data, steps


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


class _Stage39Base(ProblemGenerator):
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
    1: _b_ring_op, 2: _b_characteristic, 3: _b_zn_arith, 4: _b_units, 5: _b_zero_div_nilp,
    6: _b_field, 7: _b_domain, 8: _b_ideal, 9: _b_quotient_ring, 10: _b_poly_add_mul,
    11: _b_poly_div, 12: _b_poly_irreducible, 13: _b_quotient_field, 14: _b_ring_hom,
    15: _b_ring_kernel_image, 16: _b_assembly,
}

_TITLES = {
    1: "Ring Operation", 2: "Ring Characteristic", 3: "Modular Arithmetic", 4: "Units",
    5: "Zero Divisors and Nilpotents", 6: "Field Test", 7: "Integral Domain Test",
    8: "Ideal Test", 9: "Quotient Ring Order", 10: "Polynomial Arithmetic",
    11: "Polynomial Division", 12: "Irreducibility", 13: "Quotient Field Multiplication",
    14: "Ring Homomorphism", 15: "Ring Kernel and Image", 16: "Ring Assembly",
}

_SPECS: tuple[_Spec, ...] = tuple(
    _Spec(
        stage=f"39.{i}",
        registry=f"abstract_ring_39_{i}",
        class_name=f"AbstractRing39_{i}Generator",
        title=_TITLES[i],
        problem_type=f"abstract_ring_39_{i}",
        builder=_BUILDERS[i],
    )
    for i in range(1, 17)
)


def _register(spec: _Spec) -> None:
    cls = type(spec.class_name, (_Stage39Base,), {"_spec": spec})
    GeneratorRegistry.register(spec.registry)(cls)
    globals()[spec.class_name] = cls
    __all__.append(spec.class_name)


for _spec in _SPECS:
    _register(_spec)
