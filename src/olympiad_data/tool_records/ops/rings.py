"""Finite-ring ops (Spec 03, W-AA39): the Python lanes of band 39 (`abstract_algebra/rings.py`).

| op | question (stage) | emitters |
|---|---|---|
| `zero_divisors_nilpotents(n)` | the zero divisors and the nilpotents of Z_n (39.5) | the definitions; gcd and the radical |
| `gf_poly_sum_product(p, f, g)` | f + g and f·g over F_p, coefficients low-endian (39.10) | one (`sympy.expand(..., modulus=p)`) |
| `gf_poly_divmod(p, f, g)` | the quotient and remainder of f by g over F_p (39.11) | `sympy.div`; `sympy.quo` and `sympy.rem` |
| `gf_quotient_product(p, e, c, a, b)` | a·b in F_p[x]/(x^e + c) (39.13) | one (`sympy.rem(a * b, x ** e + c, ...)`) |
| `gf_quotient_product_linear(p, e, c, a, b)` | a·b in F_p[x]/(x^e + x + c) (39.13) | one, the same shape |

The questions write no `$…$` span: Z_n, F_p and the coefficient tuples are question numbers (`nN`) and question
structures (`dN`, a tuple of low-endian coefficients). A polynomial's variable is not a question letter, so the
lane declares it (`declare: letters=x`, `Op.fresh`), and the program builds each polynomial from its tuple with
`sum(c * x ** i for i, c in enumerate(f))`, the low-endian reading the question states.

A polynomial over F_p prints as a sympy expression whose coefficients are the representatives 0 … p − 1 (the DSL
answer's form, `2x^3+2x+2`): `sympy.expand(e, modulus=p)` reduces to that form, and the division calls take
`symmetric=False` (the default `symmetric=True` prints `x - 1` for `x + 2` over F_3). The parity test checks both
against a coefficient-list oracle.

Every op checks that its references describe the object it computes on (p prime, n ≥ 2, coefficients in
0 … p − 1, a nonzero divisor, an irreducible modulus) and raises `NotApplicable` otherwise.
"""
from __future__ import annotations

import random

import sympy

from olympiad_data.tool_records.ops.printer import Type
from olympiad_data.tool_records.ops.registry import (
    Case,
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    expr,
    fresh,
    register,
)

EXPR = Type("Expr")
SETS2 = T("Tuple[Set[Int], Set[Int]]")
EXPRS2 = T("Tuple[Expr, Expr]")

# The lead phrases and frames `rings._spin` writes around the band-39 data (seeds 1-400).
_LEADS = ("Data:", "Given", "Setup:", "Here", "Values:", "Use the stated data:", "Inputs:")
_HEADS = ("", "Finite ring task. ", "Compute exactly. ", "Work the finite case. ")


# ---------------------------------------------------------------- shared checks


def _int(arg, what: str) -> int:
    v = arg.atom.value
    if not v.is_Integer:
        raise NotApplicable(f"{what} {arg.atom.text!r} is not an integer")
    return int(v)


def _prime(arg) -> int:
    p = _int(arg, "the field size")
    if not sympy.isprime(p):
        raise NotApplicable(f"F_{p}: {p} is not prime")
    return p


def _coeffs(arg, p: int) -> list:
    """The low-endian coefficients of a question tuple `(c0,c1,...)`, each a representative 0 … p − 1."""
    node = arg.atom.node
    if node[0] != "group" or node[1] != "(" or node[2]:
        raise NotApplicable(f"{arg.atom.text!r} is not a coefficient tuple")
    out = []
    for item in node[3]:
        if item[0] != "atom" or item[1] == "name" or not item[2].isdigit():
            raise NotApplicable(f"{arg.atom.text!r} holds a coefficient that is not a natural number")
        out.append(int(item[2]))
    if not out or any(c >= p for c in out):
        raise NotApplicable(f"{arg.atom.text!r} is not a tuple of representatives of F_{p}")
    return out


def _poly(coeffs_py: str, x: str, i: str, c: str) -> str:
    """The polynomial a low-endian coefficient tuple writes."""
    return f"sum({c} * {x} ** {i} for {i}, {c} in enumerate({coeffs_py}))"


def _expr_of(coeffs: list, x):
    return sum(c * x ** i for i, c in enumerate(coeffs))


def _ref_print(coeffs: list, x) -> sympy.Expr:
    """The expression of a list of representatives (oracle side)."""
    return sympy.expand(sum(int(c) * x ** i for i, c in enumerate(coeffs)))


def _trim(c: list) -> list:
    c = list(c)
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    return c


def _mul_lists(f: list, g: list, p: int) -> list:
    out = [0] * (len(f) + len(g) - 1)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            out[i + j] = (out[i + j] + a * b) % p
    return _trim(out)


def _add_lists(f: list, g: list, p: int) -> list:
    n = max(len(f), len(g))
    return _trim([((f[i] if i < len(f) else 0) + (g[i] if i < len(g) else 0)) % p for i in range(n)])


def _divmod_lists(f: list, g: list, p: int) -> tuple:
    """Schoolbook long division over F_p on coefficient lists (low-endian)."""
    f, g = _trim(f), _trim(g)
    inv = pow(g[-1], -1, p)
    r = list(f)
    q = [0] * max(len(f) - len(g) + 1, 1)
    for k in range(len(f) - len(g), -1, -1):
        coef = r[k + len(g) - 1] * inv % p
        q[k] = coef
        for j, b in enumerate(g):
            r[k + j] = (r[k + j] - coef * b) % p
    return _trim(q), _trim(r[:len(g) - 1] or [0])


def _coeff_text(c: list) -> str:
    return "(" + ",".join(map(str, c)) + ")"


# ---------------------------------------------------------------- zero_divisors_nilpotents (39.5)


def _ring_n(n) -> int:
    v = _int(n, "the ring order")
    if v < 2:
        raise NotApplicable(f"Z_{v} has no nonzero element")
    return v


def _zd_definitions(n) -> Prog:
    """The definitions: a ≠ 0 with a·b = 0 for some b ≠ 0; a with a^k = 0 for some k in 1 … n (the index of a
    nilpotent of Z_n is at most the largest prime exponent of n, so k ≤ n finds every nilpotent)."""
    _ring_n(n)
    z, a, b, k = fresh(set(), "Z", "a", "b", "k")
    m = n.py
    return Prog((f"{z} = range({m})",),
                f"({{{a} for {a} in {z} if {a} != 0 and any({a} * {b} % {m} == 0 for {b} in {z} if {b} != 0)}}, "
                f"{{{a} for {a} in {z} if any(pow({a}, {k}, {m}) == 0 for {k} in range(1, {m} + 1))}})")


def _zd_theorems(n) -> Prog:
    """The two theorems: a nonzero a is a zero divisor of Z_n iff gcd(a, n) > 1; the nilpotents are the multiples
    of the radical of n (the product of its prime factors)."""
    _ring_n(n)
    (a,) = fresh(set(), "a")
    m = n.py
    return Prog((), f"({{{a} for {a} in range(1, {m}) if math.gcd({a}, {m}) > 1}}, "
                    f"range(0, {m}, math.prod(sympy.primefactors({m}))))")


def _zd_reference(n) -> str:
    """By the multiplication table and repeated multiplication (no gcd, no factorization)."""
    m = _ring_n(n)
    zd = [a for a in range(1, m) if any(a * b % m == 0 for b in range(1, m))]
    nil = []
    for a in range(m):
        v, seen = a % m, set()
        while v not in seen and v != 0:
            seen.add(v)
            v = v * a % m
        if v == 0:
            nil.append(a)
    return str((sympy.FiniteSet(*zd), sympy.FiniteSet(*nil)))


def _zd_parity(rng: random.Random) -> Case:
    """39.5's range: n in {4, 6, 8, 9, 10, 12, 15, 16} (`rings._b_zero_div_nilp`), and primes for the empty case."""
    n = rng.choice((4, 6, 8, 9, 10, 12, 15, 16, 7, 25, 18))
    q = (f"{rng.choice(_HEADS)}List the zero divisors and the nilpotents of the stated ring. "
         f"{rng.choice(_LEADS)} Z_{n}.")
    return Case(q, "zero_divisors_nilpotents(n1)")


@register
def zero_divisors_nilpotents() -> Op:
    return Op(
        name="zero_divisors_nilpotents",
        params=(("n", T("Int")),),
        result_type=SETS2,
        python_emitters=(Emitter("the definitions over range(n)", _zd_definitions),
                         Emitter("gcd(a, n) > 1; multiples of the radical", _zd_theorems)),
        comparator="record",
        why="the `zero divisors` and the `nilpotents` of the ring Z_n (`list the zero divisors and the nilpotents`): "
            "by the definitions over the residues, or by the gcd test and the multiples of the radical of n",
        words=("zero divisors", "nilpotents", "list the zero divisors and the nilpotents"),
        parity=_zd_parity,
        reference=_zd_reference,
        module="rings",
    )


# ---------------------------------------------------------------- gf_poly_sum_product (39.10)


def _two_polys(p, f, g, x):
    pv = _prime(p)
    cf, cg = _coeffs(f, pv), _coeffs(g, pv)
    fn, gn = (f.name or "f"), (g.name or "g")
    if fn == gn:
        fn, gn = "f", "g"
    i, c = fresh({fn, gn, x.py}, "i", "c")
    return pv, cf, cg, fn, gn, i, c


def _sum_product(p, f, g, x) -> Prog:
    _, _, _, fn, gn, i, c = _two_polys(p, f, g, x)
    xs = x.py
    return Prog((f"{fn} = {_poly(f.py, xs, i, c)}", f"{gn} = {_poly(g.py, xs, i, c)}"),
                f"(sympy.expand({fn} + {gn}, modulus={p.py}), sympy.expand({fn} * {gn}, modulus={p.py}))")


def _sum_product_reference(p, f, g) -> str:
    """On coefficient lists: termwise sum and the convolution, each reduced mod p."""
    pv = _prime(p)
    cf, cg = _coeffs(f, pv), _coeffs(g, pv)
    x = sympy.Symbol("x")
    return str((_ref_print(_add_lists(cf, cg, pv), x), _ref_print(_mul_lists(cf, cg, pv), x)))


def _poly_draw(rng: random.Random, p: int, deg: int) -> list:
    return [rng.randrange(p) for _ in range(deg)] + [rng.randint(1, p - 1)]


def _sum_product_parity(rng: random.Random) -> Case:
    """39.10's range (`rings._b_poly_add_mul`): p in {2, 3, 5, 7}, f and g of degree 1 or 2 with a nonzero lead."""
    p = rng.choice((2, 3, 5, 7))
    f, g = _poly_draw(rng, p, rng.choice((1, 2))), _poly_draw(rng, p, rng.choice((1, 2)))
    q = (f"{rng.choice(_HEADS)}Add and multiply the polynomials f and g (low-endian coeffs). "
         f"{rng.choice(_LEADS)} F_{p}, f={_coeff_text(f)}, g={_coeff_text(g)}.")
    return Case(q, "gf_poly_sum_product(n1, d1, d2)", declare="letters=x")


@register
def gf_poly_sum_product() -> Op:
    return Op(
        name="gf_poly_sum_product",
        params=(("p", T("Int")), ("f", T("Structure")), ("g", T("Structure"))),
        result_type=EXPRS2,
        python_emitters=(Emitter("sympy.expand(f + g, modulus=p), sympy.expand(f * g, modulus=p)", _sum_product),),
        comparator="record",
        why="the sum and the product of two polynomials over F_p given by `low-endian coeffs` (`add and multiply "
            "the polynomials`): each built from its tuple by enumerate, reduced by `sympy.expand(..., modulus=p)`. "
            "One emitter: a `sympy.Poly` prints as `Poly(...)`, which is not the answer's form",
        words=("add and multiply the polynomials", "low-endian coeffs"),
        parity=_sum_product_parity,
        reference=_sum_product_reference,
        module="rings",
        fresh=("x",),
    )


# ---------------------------------------------------------------- gf_poly_divmod (39.11)


def _divmod_check(p, f, g, x):
    out = _two_polys(p, f, g, x)
    if all(c == 0 for c in out[2]):
        raise NotApplicable("the divisor g is the zero polynomial")
    return out


def _divmod_div(p, f, g, x) -> Prog:
    _, _, _, fn, gn, i, c = _divmod_check(p, f, g, x)
    xs = x.py
    return Prog((), f"sympy.div({_poly(f.py, xs, i, c)}, {_poly(g.py, xs, i, c)}, {xs}, "
                    f"modulus={p.py}, symmetric=False)")


def _divmod_quo_rem(p, f, g, x) -> Prog:
    _, _, _, fn, gn, i, c = _divmod_check(p, f, g, x)
    xs = x.py
    return Prog((f"{fn} = {_poly(f.py, xs, i, c)}", f"{gn} = {_poly(g.py, xs, i, c)}"),
                f"(sympy.quo({fn}, {gn}, {xs}, modulus={p.py}, symmetric=False), "
                f"sympy.rem({fn}, {gn}, {xs}, modulus={p.py}, symmetric=False))")


def _divmod_reference(p, f, g) -> str:
    """Schoolbook long division on coefficient lists with the inverse of the lead coefficient mod p."""
    pv = _prime(p)
    q, r = _divmod_lists(_coeffs(f, pv), _coeffs(g, pv), pv)
    x = sympy.Symbol("x")
    return str((_ref_print(q, x), _ref_print(r, x)))


def _divmod_parity(rng: random.Random) -> Case:
    """39.11's range (`rings._b_poly_div`): p in {2, 3, 5, 7}, g linear, f = q·g + r with q of degree 1 or 2."""
    p = rng.choice((2, 3, 5, 7))
    g = _poly_draw(rng, p, 1)
    q0 = _poly_draw(rng, p, rng.choice((1, 2)))
    f = _add_lists(_mul_lists(q0, g, p), [rng.randrange(p)], p)
    q = (f"{rng.choice(_HEADS)}Divide f by g (low-endian coeffs). {rng.choice(_LEADS)} "
         f"F_{p}, f={_coeff_text(f)}, g={_coeff_text(g)}.")
    return Case(q, "gf_poly_divmod(n1, d1, d2)", declare="letters=x")


@register
def gf_poly_divmod() -> Op:
    return Op(
        name="gf_poly_divmod",
        params=(("p", T("Int")), ("f", T("Structure")), ("g", T("Structure"))),
        result_type=EXPRS2,
        python_emitters=(Emitter("sympy.div(f, g, x, modulus=p, symmetric=False)", _divmod_div),
                         Emitter("sympy.quo(...), sympy.rem(...)", _divmod_quo_rem)),
        comparator="record",
        why="the quotient and the remainder when one polynomial over F_p is divided by another (`divide f by g`, "
            "`low-endian coeffs`): `sympy.div`, or `sympy.quo` and `sympy.rem`, with `modulus=p` and "
            "`symmetric=False` so the coefficients print as 0 … p − 1",
        words=("divide f by g", "low-endian coeffs"),
        parity=_divmod_parity,
        reference=_divmod_reference,
        module="rings",
        fresh=("x",),
    )


# ---------------------------------------------------------------- gf_quotient_product(_linear) (39.13)


def _modulus_coeffs(e: int, c: int, linear: bool) -> list:
    out = [0] * (e + 1)
    out[e], out[0] = 1, c
    if linear:
        out[1] += 1
    return out


def _quotient_parts(p, e, c, a, b, x, linear: bool):
    pv = _prime(p)
    ev, cv = _int(e, "the modulus degree"), _int(c, "the modulus constant")
    if ev < 2 or not 0 <= cv < pv:
        raise NotApplicable(f"x^{ev} + … + {cv} is not a modulus of degree ≥ 2 over F_{pv}")
    mod = _modulus_coeffs(ev, cv, linear)
    xs = sympy.Symbol("x")
    if not sympy.Poly(_expr_of(mod, xs), xs, modulus=pv).is_irreducible:
        raise NotApplicable(f"the modulus is reducible over F_{pv}: the quotient is not a field")
    ca, cb = _coeffs(a, pv), _coeffs(b, pv)
    if max(len(ca), len(cb)) > ev:
        raise NotApplicable("an element has degree ≥ the modulus degree: it is not a reduced representative")
    an, bn = (a.name or "a"), (b.name or "b")
    if an == bn:
        an, bn = "a", "b"
    i, k = fresh({an, bn, x.py}, "i", "c")
    return pv, mod, ca, cb, an, bn, i, k


def _quotient_rem(p, e, c, a, b, x, linear: bool) -> Prog:
    _, _, _, _, an, bn, i, k = _quotient_parts(p, e, c, a, b, x, linear)
    xs = x.py
    mid = f" + {xs}" if linear else ""
    modulus = f"{xs} ** {e.py}{mid} + {c.py}"
    return Prog((), f"sympy.rem({_poly(a.py, xs, i, k)} * {_poly(b.py, xs, i, k)}, {modulus}, {xs}, "
                    f"modulus={p.py}, symmetric=False)")


def _quotient_reference(p, e, c, a, b, linear: bool) -> str:
    """The product of the coefficient lists, then long division by the modulus list."""
    pv = _prime(p)
    mod = _modulus_coeffs(int(e.atom.value), int(c.atom.value), linear)
    prod = _mul_lists(_coeffs(a, pv), _coeffs(b, pv), pv)
    _, r = _divmod_lists(prod, mod, pv)
    return str(_ref_print(r, sympy.Symbol("x")))


_QUOT = {2: (2, 1, True), 3: (2, 1, False), 5: (2, 3, False)}  # p -> (e, c, has an x term): `rings._QUOT_MODULI`


def _quotient_parity_for(linear: bool):
    def parity(rng: random.Random) -> Case:
        """39.13's range (`rings._b_quotient_field`): F_2[x]/(x^2+x+1), F_3[x]/(x^2+1), F_5[x]/(x^2+3), a and b
        any reduced pair (c0,c1)."""
        p = rng.choice([q for q, (_, _, lin) in _QUOT.items() if lin == linear])
        e, c, _ = _QUOT[p]
        mod = f"x^{e}+x+{c}" if linear else f"x^{e}+{c}"
        a = (rng.randrange(p), rng.randrange(p))
        b = (rng.randrange(p), rng.randrange(p))
        q = (f"{rng.choice(_HEADS)}Multiply a and b in the stated quotient field (low-endian coeffs). "
             f"{rng.choice(_LEADS)} F_{p}[x]/({mod}), a={_coeff_text(a)}, b={_coeff_text(b)}.")
        name = "gf_quotient_product_linear" if linear else "gf_quotient_product"
        return Case(q, f"{name}(n1, n2, n3, d1, d2)", declare="letters=x")
    return parity


def _quotient_op(linear: bool) -> Op:
    name = "gf_quotient_product_linear" if linear else "gf_quotient_product"
    form = "x^e + x + c" if linear else "x^e + c"
    return Op(
        name=name,
        params=(("p", T("Int")), ("e", T("Int")), ("c", T("Int")), ("a", T("Structure")), ("b", T("Structure"))),
        result_type=EXPR,
        python_emitters=(Emitter(f"sympy.rem(a * b, {form}, x, modulus=p, symmetric=False)",
                                 lambda p, e, c, a, b, x: _quotient_rem(p, e, c, a, b, x, linear)),),
        comparator="expr",
        why=f"the product of two elements of the `quotient field` F_p[x]/({form}) (`multiply a and b`, "
            "`low-endian coeffs`): the product of the two polynomials reduced by `sympy.rem` modulo the stated "
            "modulus over F_p; the op refuses a reducible modulus. One emitter: the reduction has one call",
        words=("quotient field", "multiply a and b", "low-endian coeffs"),
        parity=_quotient_parity_for(linear),
        reference=lambda p, e, c, a, b: _quotient_reference(p, e, c, a, b, linear),
        module="rings",
        fresh=("x",),
    )


@register
def gf_quotient_product() -> Op:
    return _quotient_op(False)


@register
def gf_quotient_product_linear() -> Op:
    return _quotient_op(True)


# ---------------------------------------------------------------- yes/no ops (W-GFIX39, maintainer ruling 4 of 2026-11-06)
#
# 39.8/40.8 (ideal), 40.1 (subgroup), 39.12 (irreducible), 39.14 (ring homomorphism) and 40.4 (homomorphism) answer
# the verdict alone since the generator fix of 2026-11-06. Each program prints the bool the condition is, and the
# lane's `read:` lines map the DSL's two labels to True and False (maintainer 2026-10-05, DESIGN-GUIDE N-29). The
# definitions emitter checks the axioms over the residues; the other emitters use a theorem (the ideals and the
# subgroups of Z_n are the multiples of a divisor of n; a degree-2 or degree-3 polynomial over a field is
# irreducible iff it has no root; an additive map from Z_n is x ↦ x·f(1)).

BOOL = Type("Bool")


def _residue_list(arg, n: int, opener: str, what: str) -> list:
    """The numbers of a question structure `{0,3}` (opener `{`) or `[0,1,2]` (opener `[`), each a residue
    0 … n − 1."""
    node = arg.atom.node
    if node[0] != "group" or node[1] != opener or node[2]:
        raise NotApplicable(f"{arg.atom.text!r} is not {what}")
    out = []
    for item in node[3]:
        if item[0] != "atom" or item[1] != "number" or not item[2].isdigit():
            raise NotApplicable(f"{arg.atom.text!r} holds an entry that is not a natural number")
        out.append(int(item[2]))
    if not out or any(v >= n for v in out):
        raise NotApplicable(f"{arg.atom.text!r} is not a list of residues of Z_{n}")
    return out


def _subset(n, s, what: str) -> tuple:
    """(n, the listed elements, the set's name in the program): a set of residues of Z_n, each listed once."""
    nv = _ring_n(n)
    elems = _residue_list(s, nv, "{", f"a set of residues ({what})")
    if len(set(elems)) != len(elems):
        raise NotApplicable(f"{s.atom.text!r} lists an element twice")
    return nv, elems, (s.name or what)


def _ideal_axioms(n, s) -> Prog:
    """The definition: 0 ∈ S, S + S ⊆ S and r·S ⊆ S for every r in Z_n (−a = (n − 1)·a, so closure under negation
    follows from absorption)."""
    _, _, name = _subset(n, s, "S")
    a, b, r = fresh({name}, "a", "b", "r")
    m = n.py
    return Prog((f"{name} = {s.py}",),
                expr(f"0 in {name} and all(({a} + {b}) % {m} in {name} for {a} in {name} for {b} in {name}) "
                     f"and all({r} * {a} % {m} in {name} for {r} in range({m}) for {a} in {name})"))


def _subgroup_axioms(n, s) -> Prog:
    """The definition: 0 ∈ H, H + H ⊆ H and −H ⊆ H."""
    _, _, name = _subset(n, s, "H")
    a, b = fresh({name}, "a", "b")
    m = n.py
    return Prog((f"{name} = {s.py}",),
                expr(f"0 in {name} and all(({a} + {b}) % {m} in {name} for {a} in {name} for {b} in {name}) "
                     f"and all(-{a} % {m} in {name} for {a} in {name})"))


def _divisor_multiples(n, s, default: str) -> Prog:
    """The theorem: the ideals (and the subgroups) of Z_n are the sets dZ_n for d ∣ n, so S is one iff it is the
    multiples of d = gcd(n, S)."""
    _, _, name = _subset(n, s, default)
    m = n.py
    return Prog((f"{name} = {s.py}",), expr(f"{name} == set(range(0, {m}, math.gcd({m}, *{name})))"))


def _closure_reference(n, s, absorb: bool) -> str:
    """Grow the set the listed elements generate (under +, and under r· for an ideal) and compare: a subset that is
    closed is the set it generates."""
    nv = _ring_n(n)
    elems = set(_residue_list(s, nv, "{", "a set of residues"))
    gen = {0} | elems
    while True:
        new = {(a + b) % nv for a in gen for b in gen} | {(-a) % nv for a in gen}
        if absorb:
            new |= {r * a % nv for r in range(nv) for a in gen}
        if new <= gen:
            break
        gen |= new
    return str(gen == elems)


_IDEAL_HEADS = ("", "Finite ring task. ", "Compute exactly. ", "Work the finite case. ", "Ideal Test. ",
                "Task (ideal Test): ", "Edge case — ", "Ideal Criterion. ", "Execute the theorem. ")
_SUBGROUP_HEADS = ("", "Compute exactly. ", "Subgroup Criterion. ", "Task (subgroup Criterion): ",
                   "Execute the theorem. ", "Finite-model task. ", "Edge case — ")


def _divisor_or_bad(rng: random.Random, n: int) -> list:
    """The generators' draw (`rings._b_ideal`, `groups._b_subgroup`): the multiples of a proper divisor of n, or
    {0, k} with 2k ∉ {0, k}; plus a random subset with 0 for the other cases of the theorem."""
    u = rng.random()
    if u < 0.4:
        d = rng.choice([d for d in range(1, n) if n % d == 0])
        return sorted({d * k % n for k in range(n)})
    if u < 0.8:
        k = rng.randint(1, n - 1)
        return sorted({0, k})
    return sorted({0} | set(rng.sample(range(1, n), rng.randint(1, max(1, n - 2)))))


def _set_text(values) -> str:
    return "{" + ",".join(map(str, values)) + "}"


def _ideal_parity(rng: random.Random) -> Case:
    """39.8 and 40.8's range: n in 6 … 12 (and 2 … 16 beyond it)."""
    n = rng.randint(6, 12) if rng.random() < 0.8 else rng.randint(2, 16)
    s = _divisor_or_bad(rng, n)
    q = (f"{rng.choice(_IDEAL_HEADS)}Is S an ideal of the stated ring? {rng.choice(_LEADS)} "
         f"Z_{n}, S={_set_text(s)}.")
    return Case(q, "zmod_ideal_test(n1, d1)")


def _subgroup_parity(rng: random.Random) -> Case:
    """40.1's range: n in 6 … 12 (and 2 … 16 beyond it)."""
    n = rng.randint(6, 12) if rng.random() < 0.8 else rng.randint(2, 16)
    h = _divisor_or_bad(rng, n)
    q = (f"{rng.choice(_SUBGROUP_HEADS)}Is H a subgroup of the ambient group? {rng.choice(_LEADS)} "
         f"Z_{n}, H={_set_text(h)}.")
    return Case(q, "zmod_subgroup_test(n1, d1)")


@register
def zmod_ideal_test() -> Op:
    return Op(
        name="zmod_ideal_test",
        params=(("n", T("Int")), ("S", T("Structure"))),
        result_type=BOOL,
        python_emitters=(Emitter("0 in S, closed under +, absorbs r·a", _ideal_axioms),
                         Emitter("S == the multiples of gcd(n, *S)", lambda n, s: _divisor_multiples(n, s, "S"))),
        comparator="record",
        why="whether a listed subset S of Z_n is an `ideal` (`is S an ideal of the stated ring`): by the ideal "
            "axioms over the residues, or by the theorem that the ideals of Z_n are the multiples of a divisor "
            "of n (`math.gcd`); prints the bool, which the lane's `read:` lines map to the labels",
        words=("ideal", "is S an ideal of the stated ring"),
        parity=_ideal_parity,
        reference=lambda n, s: _closure_reference(n, s, True),
        module="rings",
    )


@register
def zmod_subgroup_test() -> Op:
    return Op(
        name="zmod_subgroup_test",
        params=(("n", T("Int")), ("H", T("Structure"))),
        result_type=BOOL,
        python_emitters=(Emitter("0 in H, closed under + and −", _subgroup_axioms),
                         Emitter("H == the multiples of gcd(n, *H)", lambda n, s: _divisor_multiples(n, s, "H"))),
        comparator="record",
        why="whether a listed subset H of Z_n is a `subgroup` (`is H a subgroup of the ambient group`): by the "
            "subgroup axioms, or by the theorem that the subgroups of the cyclic group Z_n are the multiples of a "
            "divisor of n (`math.gcd`); prints the bool, which the lane's `read:` lines map to the labels",
        words=("subgroup", "is H a subgroup of the ambient group"),
        parity=_subgroup_parity,
        reference=lambda n, s: _closure_reference(n, s, False),
        module="rings",
    )


# ---------------------------------------------------------------- gf_poly_irreducible (39.12)


def _irreducible_parts(p, f, x):
    """Both emitters decide by roots, which settles irreducibility for degree 2 and 3 only (a degree-4 product of
    two irreducible quadratics has no root)."""
    pv = _prime(p)
    cf = _coeffs(f, pv)
    if not 3 <= len(cf) <= 4 or cf[-1] == 0:
        raise NotApplicable(f"{f.atom.text!r} is not a polynomial of degree 2 or 3 with a nonzero lead")
    name = f.name or "f"
    if name == x.py:
        name = "f"
    i, c = fresh({name, x.py}, "i", "c")
    return pv, cf, name, i, c


def _irreducible_gcd(p, f, x) -> Prog:
    """`sympy.gcd(f, x^p − x, modulus=p) == 1`: the roots of f in F_p are the roots of its gcd with x^p − x, and a
    polynomial of degree 2 or 3 is irreducible iff it has no root. (`sympy.factor_list(..., modulus=p)` prints a
    SymPy 1.13 deprecation warning on 425 of the 3,036 polynomials of degree 2-3 over F_2 … F_7, and a program's
    stderr fails it; `Poly.is_irreducible` is not in the API manifest.)"""
    _, _, name, i, c = _irreducible_parts(p, f, x)
    xs = x.py
    return Prog((), expr(f"sympy.gcd({_poly(f.py, xs, i, c)}, {xs} ** {p.py} - {xs}, modulus={p.py}) == 1"))


def _irreducible_roots(p, f, x) -> Prog:
    """The root test: a polynomial of degree 2 or 3 over a field is irreducible iff it has no root (f(r) for each
    residue r, from the low-endian coefficients)."""
    _, cf, name, i, c = _irreducible_parts(p, f, x)
    (r,) = fresh({name, x.py, i, c}, "r")
    return Prog((), expr(f"all(sum({c} * {r} ** {i} for {i}, {c} in enumerate({f.py})) % {p.py} != 0 "
                         f"for {r} in range({p.py}))"))


def _irreducible_reference(p, f) -> str:
    """Trial division by every monic polynomial of degree 1 … deg f / 2 over F_p, on coefficient lists."""
    pv = _prime(p)
    cf = _trim(_coeffs(f, pv))
    deg = len(cf) - 1
    for k in range(1, deg // 2 + 1):
        for tail in range(pv ** k):
            g = [(tail // pv ** j) % pv for j in range(k)] + [1]
            _, r = _divmod_lists(cf, g, pv)
            if r == [0]:
                return "False"
    return "True"


_IRR_HEADS = ("", "Finite ring task. ", "Compute exactly. ", "Work the finite case. ", "Irreducibility. ",
              "Task (irreducibility): ", "Edge case — ")


def _irreducible_parity(rng: random.Random) -> Case:
    """39.12's range (`rings._b_poly_irreducible`): p in {2, 3, 5}, degree 2 or 3, a nonzero lead; plus p = 7."""
    p = rng.choice((2, 3, 5, 7))
    f = _poly_draw(rng, p, rng.choice((2, 3)))
    q = (f"{rng.choice(_IRR_HEADS)}Is the polynomial f irreducible over the stated field (low-endian coeffs)? "
         f"{rng.choice(_LEADS)} F_{p}, f={_coeff_text(f)}.")
    return Case(q, "gf_poly_irreducible(n1, d1)", declare="letters=x")


@register
def gf_poly_irreducible() -> Op:
    return Op(
        name="gf_poly_irreducible",
        params=(("p", T("Int")), ("f", T("Structure"))),
        result_type=BOOL,
        python_emitters=(Emitter("sympy.gcd(f, x**p - x, modulus=p) == 1", _irreducible_gcd),
                         Emitter("no root in F_p (degree 2 or 3)", _irreducible_roots)),
        comparator="record",
        why="whether a polynomial over F_p given by `low-endian coeffs` is `irreducible` (`is the polynomial f "
            "irreducible over the stated field`), degree 2 or 3: no root in F_p, by `sympy.gcd` with x^p − x and "
            "`modulus=p`, or by f(r) for every residue r; prints the bool, which the lane's `read:` lines map to the labels",
        words=("irreducible", "is the polynomial f irreducible over the stated field", "low-endian coeffs"),
        parity=_irreducible_parity,
        reference=_irreducible_reference,
        module="rings",
        fresh=("x",),
    )


# ---------------------------------------------------------------- zmod_ring_hom_test (39.14), zmod_group_hom_test (40.4)


def _map_parts(n, d, f):
    nv, dv = _ring_n(n), _ring_n(d)
    images = _residue_list(f, dv, "[", "a list of images")
    if len(images) != nv:
        raise NotApplicable(f"{f.atom.text!r} lists {len(images)} images; Z_{nv} has {nv} elements")
    name = f.name or "f"
    return nv, dv, images, name


def _hom_pairs(n, d, f, ring: bool) -> Prog:
    """The definition over every pair (a, b) of Z_n, by two nested generators."""
    _, _, _, name = _map_parts(n, d, f)
    a, b = fresh({name}, "a", "b")
    m, k = n.py, d.py
    cond = f"{name}[({a} + {b}) % {m}] == ({name}[{a}] + {name}[{b}]) % {k}"
    if ring:
        cond += f" and {name}[{a} * {b} % {m}] == {name}[{a}] * {name}[{b}] % {k}"
    return Prog((f"{name} = {f.ordered()}",), expr(f"all({cond} for {a} in range({m}) for {b} in range({m}))"))


def _hom_product(n, d, f, ring: bool) -> Prog:
    """The definition over every pair (a, b) of Z_n, by `itertools.product`."""
    _, _, _, name = _map_parts(n, d, f)
    a, b = fresh({name}, "a", "b")
    m, k = n.py, d.py
    cond = f"{name}[({a} + {b}) % {m}] == ({name}[{a}] + {name}[{b}]) % {k}"
    if ring:
        cond += f" and {name}[{a} * {b} % {m}] == {name}[{a}] * {name}[{b}] % {k}"
    return Prog((f"{name} = {f.ordered()}",),
                expr(f"all({cond} for {a}, {b} in itertools.product(range({m}), repeat=2))"))


def _hom_generator(n, d, f, ring: bool) -> Prog:
    """The theorem: an additive map from the cyclic group Z_n is x ↦ x·f(1), well defined iff n·f(1) ≡ 0; it is
    also multiplicative iff f(1) is idempotent, f(1)² = f(1)."""
    _, _, _, name = _map_parts(n, d, f)
    (x,) = fresh({name}, "x")
    m, k = n.py, d.py
    cond = f"all({name}[{x}] == {x} * {name}[1] % {k} for {x} in range({m})) and {m} * {name}[1] % {k} == 0"
    if ring:
        cond += f" and {name}[1] * {name}[1] % {k} == {name}[1]"
    return Prog((f"{name} = {f.ordered()}",), expr(cond))


def _hom_reference(n, d, f, ring: bool) -> str:
    """The addition and multiplication tables of Z_n mapped entry by entry and compared with the tables of Z_d."""
    nv, dv, images, _ = _map_parts(n, d, f)
    add_ok = all(images[(a + b) % nv] == (images[a] + images[b]) % dv for a in range(nv) for b in range(nv))
    mul_ok = all(images[a * b % nv] == images[a] * images[b] % dv for a in range(nv) for b in range(nv))
    return str(add_ok and (mul_ok or not ring))


_HOM_PAIRS = ((6, 3), (9, 3), (12, 3), (12, 4), (15, 3), (15, 5), (8, 4), (16, 4), (10, 5), (20, 4), (20, 5),
              (18, 3), (18, 6), (21, 7), (24, 4), (24, 8), (6, 2), (8, 2), (12, 6))
_HOM_HEADS = ("", "Finite ring task. ", "Compute exactly. ", "Work the finite case. ", "Ring Homomorphism. ",
              "Homomorphism Execution. ", "Execute the theorem. ", "Edge case — ")


def _map_draw(rng: random.Random, n: int, d: int) -> list:
    """x mod d, a transposition of two of its images (the generators' negative draw), x·e mod d for a random e, or
    a random list."""
    u = rng.random()
    m = [x % d for x in range(n)]
    if u < 0.35:
        return m
    if u < 0.7:
        i, j = rng.sample(range(n), 2)
        m[i], m[j] = m[j], m[i]
        return m
    if u < 0.9:
        e = rng.randrange(d)
        return [x * e % d for x in range(n)]
    return [rng.randrange(d) for _ in range(n)]


def _hom_parity_for(ring: bool):
    def parity(rng: random.Random) -> Case:
        """39.14's and 40.4's range: (n, d) with d ∣ n (`rings._b_ring_hom`, `groups._b_hom`), and a few more."""
        n, d = rng.choice(_HOM_PAIRS)
        m = _map_draw(rng, n, d)
        word = "a ring homomorphism" if ring else "a homomorphism"
        q = (f"{rng.choice(_HOM_HEADS)}Is the stated map f {word}? {rng.choice(_LEADS)} "
             f"f:Z_{n}→Z_{d}, f=[{','.join(map(str, m))}].")
        name = "zmod_ring_hom_test" if ring else "zmod_group_hom_test"
        return Case(q, f"{name}(n1, n2, d1)")
    return parity


def _hom_op(ring: bool) -> Op:
    name = "zmod_ring_hom_test" if ring else "zmod_group_hom_test"
    what = "ring homomorphism" if ring else "homomorphism"
    laws = "f(a + b) = f(a) + f(b) and f(ab) = f(a)f(b)" if ring else "f(a + b) = f(a) + f(b)"
    tail = (", multiplicative iff f(1)² = f(1)" if ring else "")
    return Op(
        name=name,
        params=(("n", T("Int")), ("d", T("Int")), ("f", T("Structure"))),
        result_type=BOOL,
        python_emitters=(Emitter("every pair by nested generators", lambda n, d, f: _hom_pairs(n, d, f, ring)),
                         Emitter("every pair by itertools.product", lambda n, d, f: _hom_product(n, d, f, ring)),
                         Emitter("x ↦ x·f(1), n·f(1) ≡ 0" + tail, lambda n, d, f: _hom_generator(n, d, f, ring))),
        comparator="record",
        why=f"whether a map f: Z_n → Z_d listed by its images is a `{what}` (`is the stated map f a {what}`): "
            f"{laws} over every pair, by nested generators or `itertools.product`, or the theorem that an additive "
            f"map from Z_n is x ↦ x·f(1) with n·f(1) ≡ 0{tail}; prints the bool, which the lane's `read:` lines map "
            "to the labels",
        words=(what, f"is the stated map f a {what}"),
        parity=_hom_parity_for(ring),
        reference=lambda n, d, f: _hom_reference(n, d, f, ring),
        module="rings",
    )


@register
def zmod_ring_hom_test() -> Op:
    return _hom_op(True)


@register
def zmod_group_hom_test() -> Op:
    return _hom_op(False)
