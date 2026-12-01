"""Exact symbolic expression core for the Olympiad curriculum.

This is a DERIVATION engine, not a CAS: every module built on top of this one
emits an explicit step ledger, and the final value is a by-product of the
ledger.  This module owns the representation and the canonical normal form
that makes those ledgers deterministic.

Representation (immutable tuples, integer opcode first):

    (NUM, p, q)          exact rational p/q, q > 0, gcd(p, q) = 1
    (VAR, name)          a variable, e.g. ("x")
    (CONST, name)        symbolic constant: "π" or "e"
    (ADD, t1, t2, ...)   n-ary sum, >= 2 terms, canonical order (see below)
    (MUL, f1, f2, ...)   n-ary product, >= 2 factors, canonical order,
                         numeric coefficient (if != 1) always first
    (POW, base, exp)     power
    (FUN, name, *args)   function application: sin, cos, ln, |.|, log(b, u), ...

Exact arithmetic only — no floats anywhere.  exp(u) is represented as
POW(e, u) so exponential and power rules unify.  sqrt(u) is POW(u, 1/2).

CANONICAL NORMAL FORM (determinism of every ledger depends on this):

* rationals are always reduced with positive denominator;
* ADD is flattened; like terms (same non-numeric part) are combined; zero
  terms dropped; terms sorted by (total degree DESCENDING, structural key
  ASCENDING) — so polynomials render naturally as ``x^2 − 3x + 2``;
* MUL is flattened; the rational coefficient is collected and placed first;
  factors with equal base and numeric exponents are merged via exponent
  addition; factors sorted by structural key ASCENDING; any zero factor
  collapses the product to 0;
* POW: u^0 -> 1, u^1 -> u, rational^integer is evaluated, rational^(p/q)
  extracts the largest perfect q-th power (√8 -> 2·√2), (u^m)^n -> u^(m·n)
  for integer m, n;
* FUN: table-driven auto-evaluation at special points (sin(kπ/6), sin(kπ/4),
  exp(0), ln(1), ln(e^u) -> u, ...) happens at construction time.

Because the form is canonical, tuple equality IS semantic equality for the
fragment the engine manipulates, and the structural sort key below is a total
deterministic order.  There is no randomness anywhere in this package.
"""

from __future__ import annotations

from math import gcd, isqrt
from fractions import Fraction
from typing import Iterable

# --------------------------------------------------------------------------
# Opcodes
# --------------------------------------------------------------------------

NUM = 0
VAR = 1
CONST = 2
ADD = 3
MUL = 4
POW = 5
FUN = 6

Expr = tuple

# Frequently used atoms (shared tuples: cheap equality checks, less alloc).
ZERO: Expr = (NUM, 0, 1)
ONE: Expr = (NUM, 1, 1)
TWO: Expr = (NUM, 2, 1)
NEG_ONE: Expr = (NUM, -1, 1)
HALF: Expr = (NUM, 1, 2)
PI: Expr = (CONST, "π")
E: Expr = (CONST, "e")
X: Expr = (VAR, "x")

# --------------------------------------------------------------------------
# Rational helpers (raw int pairs — faster than Fraction in the hot path)
# --------------------------------------------------------------------------


def num(p: int, q: int = 1) -> Expr:
    """Canonical rational node p/q."""
    if q == 0:
        raise ZeroDivisionError("rational with zero denominator")
    if q < 0:
        p, q = -p, -q
    g = gcd(p, q)
    if g > 1:
        p //= g
        q //= g
    if q == 1:
        if p == 0:
            return ZERO
        if p == 1:
            return ONE
        if p == -1:
            return NEG_ONE
        if p == 2:
            return TWO
    return (NUM, p, q)


def from_fraction(f: Fraction | int) -> Expr:
    if isinstance(f, int):
        return num(f)
    return num(f.numerator, f.denominator)


def to_fraction(e: Expr) -> Fraction:
    if e[0] != NUM:
        raise ValueError(f"not a rational literal: {e!r}")
    return Fraction(e[1], e[2])


def is_num(e: Expr) -> bool:
    return e[0] == NUM


def is_int(e: Expr) -> bool:
    return e[0] == NUM and e[2] == 1


def _q_add(a: Expr, b: Expr) -> Expr:
    return num(a[1] * b[2] + b[1] * a[2], a[2] * b[2])


def _q_mul(a: Expr, b: Expr) -> Expr:
    return num(a[1] * b[1], a[2] * b[2])


def _q_pow(a: Expr, n: int) -> Expr:
    if n >= 0:
        return (NUM, a[1] ** n, a[2] ** n) if a[2] != 1 or a[1] not in (0, 1) else num(a[1] ** n)
    if a[1] == 0:
        raise ZeroDivisionError("0 raised to a negative power")
    return num(a[2] ** -n, a[1] ** -n)


# --------------------------------------------------------------------------
# Structural ordering (total, deterministic)
# --------------------------------------------------------------------------


def struct_key(e: Expr):
    """Total deterministic order over canonical expressions.

    Key layout: (opcode, payload...) where the payload is recursively keyed.
    Only same-opcode payloads are ever compared element-to-element, so mixed
    int/str comparisons cannot occur.
    """
    op = e[0]
    if op == NUM:
        # Numeric order (p1/q1 < p2/q2  <=>  p1*q2 < p2*q1) is not expressible
        # as a per-element tuple; structural (p, q) order is used instead.
        # It is deterministic, which is the property that matters.
        return (NUM, e[1], e[2])
    if op == VAR or op == CONST:
        return (op, e[1])
    if op == FUN:
        return (FUN, e[1], tuple(struct_key(a) for a in e[2:]))
    if op == POW:
        return (POW, struct_key(e[1]), struct_key(e[2]))
    # ADD / MUL
    return (op, tuple(struct_key(t) for t in e[1:]))


def degree(e: Expr) -> int:
    """Total degree in all variables; FUN/CONST count as degree 0.

    Non-integer and symbolic exponents count as 0 (they only need a
    deterministic answer, not a mathematically deep one — this feeds the
    canonical ADD ordering)."""
    op = e[0]
    if op == VAR:
        return 1
    if op == POW:
        b, ex = e[1], e[2]
        if ex[0] == NUM and ex[2] == 1:
            return degree(b) * ex[1]
        return 0
    if op == MUL:
        return sum(degree(f) for f in e[1:])
    if op == ADD:
        return max(degree(t) for t in e[1:])
    return 0


def _add_sort_key(term: Expr):
    return (-degree(term), struct_key(_strip_coeff(term)[1]), struct_key(term))


def _strip_coeff(term: Expr) -> tuple[Expr, Expr]:
    """Split a canonical term into (numeric coefficient, rest)."""
    op = term[0]
    if op == NUM:
        return term, ONE
    if op == MUL and term[1][0] == NUM:
        rest = term[2:]
        return term[1], rest[0] if len(rest) == 1 else (MUL, *rest)
    return ONE, term


# --------------------------------------------------------------------------
# Radical extraction (exact roots of rationals)
# --------------------------------------------------------------------------


def _perfect_root(n: int, k: int) -> int | None:
    """Integer k-th root of n >= 0 if exact, else None."""
    if n in (0, 1):
        return n
    r = round(n ** (1.0 / k))  # float only as a SEED for the exact check
    for cand in (r - 1, r, r + 1):
        if cand >= 0 and cand ** k == n:
            return cand
    return None


def _extract_kth(n: int, k: int) -> tuple[int, int]:
    """n = outer^k * inner with outer maximal (n >= 1). Trial division —
    curriculum magnitudes are small."""
    outer, inner = 1, 1
    d = 2
    m = n
    while d * d <= m:
        if m % d == 0:
            cnt = 0
            while m % d == 0:
                m //= d
                cnt += 1
            outer *= d ** (cnt // k)
            inner *= d ** (cnt % k)
        d += 1
    inner *= m
    return outer, inner


# --------------------------------------------------------------------------
# Constructors (ALL algebra goes through these; they enforce the normal form)
# --------------------------------------------------------------------------


def var(name: str) -> Expr:
    return (VAR, name)


def add(*terms: Expr) -> Expr:
    """Canonical n-ary sum.

    Invariant: a canonical ADD never contains a ``NUM·(ADD)`` term — numeric
    coefficients distribute over sums during flattening (so ``n − (n+1)``
    combines to ``−1``).  General products of sums stay factored; only the
    numeric-coefficient case distributes."""
    flat: list[Expr] = []
    const_p, const_q = 0, 1
    stack = list(terms)
    while stack:
        t = stack.pop()
        if t[0] == ADD:
            stack.extend(t[1:])
        elif t[0] == MUL and len(t) == 3 and t[1][0] == NUM and t[2][0] == ADD:
            c = t[1]
            stack.extend(mul(c, s) for s in t[2][1:])
        else:
            flat.append(t)
    flat.reverse()  # stack inverted the caller's order; restore determinism
    # combine like terms keyed by the non-numeric part
    buckets: dict[Expr, tuple[int, int]] = {}
    order: list[Expr] = []
    for t in flat:
        if t[0] == NUM:
            const_p, const_q = const_p * t[2] + t[1] * const_q, const_q * t[2]
            g = gcd(const_p, const_q)
            if g > 1:
                const_p //= g
                const_q //= g
            continue
        coeff, rest = _strip_coeff(t)
        if rest in buckets:
            cp, cq = buckets[rest]
            buckets[rest] = (cp * coeff[2] + coeff[1] * cq, cq * coeff[2])
        else:
            buckets[rest] = (coeff[1], coeff[2])
            order.append(rest)
    out: list[Expr] = []
    for rest in order:
        cp, cq = buckets[rest]
        c = num(cp, cq)
        if c[1] == 0:
            continue
        out.append(rest if c == ONE else mul(c, rest))
    if const_p != 0:
        out.append(num(const_p, const_q))
    if not out:
        return ZERO
    if len(out) == 1:
        return out[0]
    out.sort(key=_add_sort_key)
    return (ADD, *out)


def mul(*factors: Expr) -> Expr:
    """Canonical n-ary product."""
    flat: list[Expr] = []
    coeff_p, coeff_q = 1, 1
    for f in factors:
        if f[0] == MUL:
            flat.extend(f[1:])
        else:
            flat.append(f)
    # merge same-base powers (numeric OR symbolic exponents: r^(n+1)·r^(−n)=r)
    bases: dict[Expr, Expr] = {}   # base -> exponent Expr
    order: list[Expr] = []
    for f in flat:
        if f[0] == NUM:
            if f[1] == 0:
                return ZERO
            coeff_p *= f[1]
            coeff_q *= f[2]
            continue
        if f[0] == POW:
            base, ex = f[1], f[2]
        else:
            base, ex = f, ONE
        if base in bases:
            bases[base] = add(bases[base], ex)
        else:
            bases[base] = ex
            order.append(base)
    out: list[Expr] = []
    rebuilt = False
    for base in order:
        exponent = bases[base]
        p = pow_(base, exponent)
        if p[0] == NUM:
            if p[1] == 0:
                return ZERO
            coeff_p *= p[1]
            coeff_q *= p[2]
        elif p != ONE:
            expected = base if exponent == ONE else (POW, base, exponent)
            if p != expected:
                rebuilt = True  # pow_ transformed the base (|u|^2k, (u^m)^n, …)
            out.append(p)
    if rebuilt:
        # a transformed factor may now share a base with another factor —
        # one more canonicalisation pass reaches the fixed point
        return mul(num(coeff_p, coeff_q), *out)
    # combine same-exponent positive radicals: √2·√3 = √6, 2^(1/3)·5^(1/3)=10^(1/3)
    rad_groups: dict[tuple[int, int], list[int]] = {}
    for i, p in enumerate(out):
        if p[0] == POW and p[1][0] == NUM and p[1][1] > 0 and p[1][2] == 1 \
                and p[2][0] == NUM and p[2][2] > 1:
            rad_groups.setdefault((p[2][1], p[2][2]), []).append(i)
    for key, idxs in rad_groups.items():
        if len(idxs) < 2:
            continue
        base_prod = 1
        for i in idxs:
            base_prod *= out[i][1][1]
        combined = pow_(num(base_prod), num(*key))
        keep = [p for i, p in enumerate(out) if i not in idxs]
        return mul(num(coeff_p, coeff_q), combined, *keep)
    g = gcd(coeff_p, coeff_q)
    if g > 1:
        coeff_p //= g
        coeff_q //= g
    if coeff_q < 0:
        coeff_p, coeff_q = -coeff_p, -coeff_q
    if not out:
        return num(coeff_p, coeff_q)
    out.sort(key=struct_key)
    # distribute a numeric coefficient over a single ADD factor:
    # 3·(x+2) stays 3·(x+2)?  NO — canonical form keeps products factored;
    # expansion is an explicit, ledger-visible operation (see expand()).
    if coeff_p == 1 and coeff_q == 1:
        return out[0] if len(out) == 1 else (MUL, *out)
    return (MUL, num(coeff_p, coeff_q), *out)


def pow_(base: Expr, exponent: Expr) -> Expr:
    """Canonical power."""
    if exponent == ZERO:
        return ONE
    if exponent == ONE:
        return base
    if base == ONE:
        return ONE
    if base[0] == NUM and exponent[0] == NUM:
        if exponent[2] == 1:                       # rational ^ integer
            return _q_pow(base, exponent[1])
        # rational ^ (p/q): extract perfect q-th powers exactly
        return _radical(base, exponent)
    if base[0] == POW:
        inner_exp = base[2]
        if exponent[0] == NUM and exponent[2] == 1:
            # (u^v)^c = u^(v·c) for integer c (valid for symbolic v too)
            if inner_exp[0] == NUM and inner_exp[2] == 1:
                return pow_(base[1], num(inner_exp[1] * exponent[1]))
            return pow_(base[1], mul(inner_exp, exponent))
    if base[0] == FUN and base[1] == "abs" and exponent[0] == NUM \
            and exponent[2] == 1 and exponent[1] % 2 == 0:
        # |u|^(2k) == u^(2k) — needed so d/dx ln|u| == u′/u canonically
        return pow_(base[2], exponent)
    if base[0] == MUL and exponent[0] == NUM and exponent[2] == 1:
        # (a·b)^n -> a^n · b^n  (safe for integer n)
        return mul(*[pow_(f, exponent) for f in base[1:]])
    return (POW, base, exponent)


def _radical(base: Expr, exponent: Expr) -> Expr:
    """rational ^ (p/q) with maximal exact extraction. Result is canonical:
    (coeff) · inner^(1/q) with inner a q-th-power-free positive integer."""
    p, q = exponent[1], exponent[2]
    bp, bq = base[1], base[2]
    if bp == 0:
        if p > 0:
            return ZERO
        raise ZeroDivisionError("0 raised to a negative power")
    if bp < 0:
        # negative base with fractional exponent: keep symbolic only for odd q
        if q % 2 == 1:
            inner = _radical(num(-bp, bq), exponent)
            return mul(NEG_ONE, inner) if p % 2 == 1 else inner
        return (POW, base, exponent)
    if p < 0:
        # a^(-p/q) = (1/a)^(p/q)
        return _radical(num(bq, bp), num(-p, q))
    # a^(p/q) = (a^p)^(1/q)
    n_p, n_q = bp ** p, bq ** p
    # rationalise: (n_p/n_q)^(1/q) = (n_p * n_q^(q-1))^(1/q) / n_q
    n = n_p * n_q ** (q - 1)
    outer, inner = _extract_kth(n, q)
    coeff = num(outer, n_q)
    if inner == 1:
        return coeff
    root = (POW, num(inner), num(1, q))
    return root if coeff == ONE else mul(coeff, root)


def sub(a: Expr, b: Expr) -> Expr:
    return add(a, neg(b))


def neg(a: Expr) -> Expr:
    if a[0] == NUM:
        return num(-a[1], a[2])
    return mul(NEG_ONE, a)


def div(a: Expr, b: Expr) -> Expr:
    if b[0] == NUM:
        if b[1] == 0:
            raise ZeroDivisionError("division by zero")
        return mul(a, num(b[2], b[1]))
    return mul(a, pow_(b, NEG_ONE))


def sqrt(a: Expr) -> Expr:
    return pow_(a, HALF)


def exp(u: Expr) -> Expr:
    return pow_(E, u)


# --------------------------------------------------------------------------
# Function application with special-value auto-evaluation
# --------------------------------------------------------------------------

# sin at r·π for r in [0, 2) with denominator in {1, 2, 3, 4, 6}.
# Values are constructor thunks so radical extraction stays canonical.
_SIN_TABLE: dict[tuple[int, int], Expr] = {}
_COS_TABLE: dict[tuple[int, int], Expr] = {}


def _fill_trig_tables() -> None:
    root2_over2 = mul(HALF, (POW, TWO, HALF))
    root3_over2 = mul(HALF, (POW, (NUM, 3, 1), HALF))
    half = HALF
    # Fill one full period (angle = r·π, r ∈ [0, 2)) from first-quadrant
    # reference values via the quadrant symmetries.
    quads = [
        (Fraction(0), ZERO, ONE),
        (Fraction(1, 6), half, root3_over2),
        (Fraction(1, 4), root2_over2, root2_over2),
        (Fraction(1, 3), root3_over2, half),
        (Fraction(1, 2), ONE, ZERO),
    ]
    for ref, s, c in quads:
        for r, sv, cv in (
            (ref, s, c),                                  # QI
            (Fraction(1) - ref, s, neg(c)),               # QII
            (Fraction(1) + ref, neg(s), neg(c)),          # QIII
            (Fraction(2) - ref, neg(s), c),               # QIV
        ):
            r %= 2
            key = (r.numerator, r.denominator)
            _SIN_TABLE.setdefault(key, sv)
            _COS_TABLE.setdefault(key, cv)


_fill_trig_tables()


def _pi_multiple(u: Expr) -> tuple[int, int] | None:
    """If u == (p/q)·π, return (p mod 2q normalised) as (p, q), else None."""
    if u == ZERO:
        return (0, 1)
    if u == PI:
        return (1, 1)
    if u[0] == MUL and len(u) == 3 and u[1][0] == NUM and u[2] == PI:
        p, q = u[1][1], u[1][2]
        p %= 2 * q
        g = gcd(p, q) or 1
        return (p // g, q // g) if p else (0, 1)
    return None


def fun(name: str, *args: Expr) -> Expr:
    """Function application with table-driven exact evaluation."""
    if name == "exp":
        return pow_(E, args[0])
    if name == "sqrt":
        return pow_(args[0], HALF)
    u = args[0]
    if name == "sin":
        r = _pi_multiple(u)
        if r is not None and r in _SIN_TABLE:
            return _SIN_TABLE[r]
        if u[0] == NUM and u[1] == 0:
            return ZERO
    elif name == "cos":
        r = _pi_multiple(u)
        if r is not None and r in _COS_TABLE:
            return _COS_TABLE[r]
        if u[0] == NUM and u[1] == 0:
            return ONE
    elif name == "tan":
        r = _pi_multiple(u)
        if r is not None and r in _SIN_TABLE:
            c = _COS_TABLE[r]
            if c == ZERO:
                raise ZeroDivisionError(f"tan undefined at {r[0]}π/{r[1]}")
            return div(_SIN_TABLE[r], c)
        if u == ZERO:
            return ZERO
    elif name == "ln":
        if u == ONE:
            return ZERO
        if u == E:
            return ONE
        if u[0] == POW and u[1] == E:
            return u[2]
    elif name == "log":
        b, x_ = args
        if x_ == ONE:
            return ZERO
        if x_ == b:
            return ONE
        if x_[0] == NUM and b[0] == NUM and b[2] == 1 and x_[2] == 1 and b[1] > 1:
            # exact integer log when x is a perfect power of b
            k, m = 0, x_[1]
            while m > 1 and m % b[1] == 0:
                m //= b[1]
                k += 1
            if m == 1:
                return num(k)
    elif name == "abs":
        if u[0] == NUM:
            return num(abs(u[1]), u[2])
    elif name in ("sinh", "tanh") and u == ZERO:
        return ZERO
    elif name == "cosh" and u == ZERO:
        return ONE
    elif name in ("arcsin", "arctan") and u == ZERO:
        return ZERO
    elif name == "arcsin" and u == ONE:
        return mul(HALF, PI)
    elif name == "arccos":
        if u == ONE:
            return ZERO
        if u == ZERO:
            return mul(HALF, PI)
    elif name in ("floor", "ceil") and u[0] == NUM:
        return num(u[1] // u[2] if name == "floor" else -((-u[1]) // u[2]))
    return (FUN, name, *args)


# --------------------------------------------------------------------------
# Substitution / evaluation / expansion
# --------------------------------------------------------------------------


def subst(e: Expr, name: str, value: Expr) -> Expr:
    """Substitute value for variable `name`, re-canonicalising bottom-up."""
    op = e[0]
    if op == VAR:
        return value if e[1] == name else e
    if op == NUM or op == CONST:
        return e
    if op == ADD:
        return add(*[subst(t, name, value) for t in e[1:]])
    if op == MUL:
        return mul(*[subst(f, name, value) for f in e[1:]])
    if op == POW:
        return pow_(subst(e[1], name, value), subst(e[2], name, value))
    return fun(e[1], *[subst(a, name, value) for a in e[2:]])


def eval_at(e: Expr, name: str, value: Expr) -> Expr:
    """Exact evaluation = substitution under the canonical constructors."""
    return subst(e, name, value)


def free_vars(e: Expr) -> tuple[str, ...]:
    """Sorted tuple of variable names appearing in e (deterministic)."""
    out: set[str] = set()
    _collect_vars(e, out)
    return tuple(sorted(out))


def _collect_vars(e: Expr, out: set) -> None:
    op = e[0]
    if op == VAR:
        out.add(e[1])
    elif op in (ADD, MUL):
        for t in e[1:]:
            _collect_vars(t, out)
    elif op == POW:
        _collect_vars(e[1], out)
        _collect_vars(e[2], out)
    elif op == FUN:
        for a in e[2:]:
            _collect_vars(a, out)


def contains_var(e: Expr, name: str) -> bool:
    op = e[0]
    if op == VAR:
        return e[1] == name
    if op == NUM or op == CONST:
        return False
    if op == FUN:
        return any(contains_var(a, name) for a in e[2:])
    return any(contains_var(t, name) for t in e[1:])


def _needs_expand(e: Expr) -> bool:
    op = e[0]
    if op in (NUM, VAR, CONST):
        return False
    if op == MUL:
        return any(f[0] == ADD or _needs_expand(f) for f in e[1:])
    if op == POW:
        b, ex = e[1], e[2]
        if b[0] == ADD and ex[0] == NUM and ex[2] == 1 and 1 < ex[1] <= 6:
            return True
        return _needs_expand(b)
    if op == ADD:
        return any(_needs_expand(t) for t in e[1:])
    return any(_needs_expand(a) for a in e[2:])


def expand(e: Expr) -> Expr:
    """Distribute products over sums and expand integer powers of sums.

    This is an EXPLICIT operation, never automatic: canonical form keeps
    factored structure so a ledger can show the expansion as its own step."""
    if not _needs_expand(e):
        return e
    op = e[0]
    if op in (NUM, VAR, CONST):
        return e
    if op == ADD:
        return add(*[expand(t) for t in e[1:]])
    if op == POW:
        b, ex = expand(e[1]), e[2]
        if b[0] == ADD and ex[0] == NUM and ex[2] == 1 and 1 < ex[1] <= 6:
            out = b
            for _ in range(ex[1] - 1):
                out = _dist(out, b)
            return out
        return pow_(b, ex)
    if op == MUL:
        factors = [expand(f) for f in e[1:]]
        out = factors[0]
        for f in factors[1:]:
            out = _dist(out, f)
        return out
    return fun(e[1], *[expand(a) for a in e[2:]])


def _dist(a: Expr, b: Expr) -> Expr:
    a_terms = a[1:] if a[0] == ADD else (a,)
    b_terms = b[1:] if b[0] == ADD else (b,)
    return add(*[mul(x, y) for x in a_terms for y in b_terms])


# --------------------------------------------------------------------------
# Polynomial bridge (interop with utils/exact_polynomial coefficient tuples)
# --------------------------------------------------------------------------


def poly_expr(coeffs: Iterable[Fraction | int], name: str = "x") -> Expr:
    """Low-to-high coefficient sequence -> canonical expression."""
    x_ = (VAR, name)
    terms = []
    for k, c in enumerate(coeffs):
        cf = from_fraction(c)
        if cf == ZERO:
            continue
        terms.append(mul(cf, pow_(x_, num(k))))
    return add(*terms) if terms else ZERO


def poly_coeffs(e: Expr, name: str = "x") -> tuple[Fraction, ...] | None:
    """Expression -> low-to-high Fraction coefficients, or None if not a
    polynomial in `name` (other symbols allowed only if absent)."""
    coeffs: dict[int, Fraction] = {}
    if not _collect_poly(e, name, Fraction(1), 0, coeffs):
        return None
    if not coeffs:
        return (Fraction(0),)
    top = max(coeffs)
    return tuple(coeffs.get(k, Fraction(0)) for k in range(top + 1))


def _collect_poly(e: Expr, name: str, scale: Fraction, shift: int, out: dict) -> bool:
    op = e[0]
    if op == NUM:
        out[shift] = out.get(shift, Fraction(0)) + scale * Fraction(e[1], e[2])
        return True
    if op == VAR:
        if e[1] != name:
            return False
        out[shift + 1] = out.get(shift + 1, Fraction(0)) + scale
        return True
    if op == POW:
        b, ex = e[1], e[2]
        if b[0] == VAR and b[1] == name and ex[0] == NUM and ex[2] == 1 and ex[1] > 0:
            k = shift + ex[1]
            out[k] = out.get(k, Fraction(0)) + scale
            return True
        return False
    if op == ADD:
        return all(_collect_poly(t, name, scale, shift, out) for t in e[1:])
    if op == MUL:
        c = Fraction(1)
        deg_shift = shift
        core: list[Expr] = []
        for f in e[1:]:
            if f[0] == NUM:
                c *= Fraction(f[1], f[2])
            elif f[0] == VAR and f[1] == name:
                deg_shift += 1
            elif f[0] == POW and f[1] == (VAR, name) and f[2][0] == NUM and f[2][2] == 1 and f[2][1] > 0:
                deg_shift += f[2][1]
            else:
                core.append(f)
        if not core:
            out[deg_shift] = out.get(deg_shift, Fraction(0)) + scale * c
            return True
        return False
    return False
