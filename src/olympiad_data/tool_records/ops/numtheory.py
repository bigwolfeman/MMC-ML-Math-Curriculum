"""Number-theory ops (Spec 03 §3.3, task T-304; design: op-table.md §2.4).

Each emitter is the program a careful engineer writes for the question, from
the typed atoms only (registry.py); the compiler applies the canonical print.

    verdicts        square_mod_solvable, linear_mod_solvable, crt_solvable, divides,
                    divides_at_class, valuation_at_least, sum_two_squares,
                    gcd_on_class_is, is_primitive_triple, euclid_params_primitive
    residues        residue_set, square_residues, congruence_solutions, residue_at_class,
                    powmod, order, totient, mod_inverse, factorial_mod, valuation, gcd_on_class
    CRT             crt_merge, crt_merge3, crt_then_power
    Diophantine     normalize_by_gcd, bezout_family, bezout_particular, pell_first,
                    factor_pairs, exp_diophantine
    Euclid triples  euclid_triple, euclid_recover, euclid_from_even_leg, euclid_n_from
    bands 16, 23    euler_residue, square_residue_table, square_mod_verdict, phi_tau_sigma_product,
    (W-B3)          pell_first_or_none, two_square_pairs, zero_term_square_x, zero_term_square_y,
                    blocking_prime, power_order_mod_two_power, pell_residues

Arguments. Most ops read the question's numbers (`nN`), in the order the op
names them; the lane's op line says which number is which, per question
template. A number reads the same in prose (`$x\\equiv 8$ mod 12`, `the
7-adic valuation of`) and in a span, and much of this band writes its data
in prose or in spans the transcriber leaves as residue (`v_2(...)`,
`\\varphi(72)`, `(17-1)!`, `(369,800,881)`). An op reads a span where the
expression itself is the data: `residue_set` (the polynomial), `divides_at_class`
and `congruence_solutions` (the divisibility or congruence), `residue_at_class`
(the polynomial), `valuation`/`divides` (a product of powers), `sum_two_squares`
and `bezout_family` (the equation, whose letters the program declares).

Verdicts print the DSL's labels, positive first, the predicate never negated
(STYLE §4.4): `'solution exists'`/`'no solution'` for solvability,
`'yes'`/`'no'` for a claim, `'primitive triple'`/`'not primitive'` for a
triple. An op line holds no literal, so each op prints the vocabulary most of
its lanes use; a lane with another vocabulary (8.1 `converse_residue` answers
yes/no) maps it with a `read:` line.

Where this module departs from op-table.md §2.4 (the op-table sections carry
an `S3-3N:` line with the reason):
- ops take numbers where the table took a span, for the prose and residue
  reasons above, and so the label arguments of the table are gone (an op line
  cannot hold a literal);
- `square_residues(m)` (8.1 "List the square residues modulo 8": no span) and
  `crt_merge3` (23.13: three congruences) are separate ops, because the
  registry fixes an op's arity; `euclid_from_even_leg(b, c)` serves the prose
  lane 8.7 "Use the even leg 10,200 and hypotenuse 12,601";
- `gcd_on_class` returns an Int: the set of gcds over one period of the class
  (strategy.md §9 F-1, `range(r, m * (b - a), m)`), unpacked into one name, so
  the program raises unless the gcd is the one value the question says is fixed
  (W-OPFIX 2026-11-07: the representative form `gcd(r + a, r + b)` dropped the
  modulus, a given, and checked one member of the class);
- `crt_merge` prints the class `(x, M)` or `'no solution'`, under the result
  type `Label` (the printer passes it through; the lane types the two outcomes).
  W-LIBFIRST (2026-11-07): its emitters are library calls only, `crt` where the
  moduli are pairwise coprime (its contract) and `solve_congruence` for any moduli;
  the old `crt(...)[0] % math.lcm(...)` repair and the search over one lcm are gone
  (`crt_then_power`, 23.14, keeps its own pair for a later wave);
- W-B3 (2026-10-08): `congruence_solutions` adds a `sympy.gcdex` shape (a written
  `a x ≡ b` only, so 8.5's divisibility forms keep their two variants) and
  `square_roots_mod` a `sympy.quadratic_congruence` shape (16.1 is its only
  lane); `square_residue_table` and `square_mod_verdict` reuse the emitters of
  `square_residues` and `square_mod_solvable` and add the API map's 16.13 and
  16.20 calls, so the draw keys of band 8's lanes keep their variants;
- not registered: `int.bit_length` (the API manifest does not keep it;
  `sympy.ntheory.modular.solve_congruence` is kept since W-LIBFIRST), `sympy.diop_DN` and
  `sympy.sum_of_squares` (no dotted path under `import sympy`, caution C-3).
"""
from __future__ import annotations

import ast
import functools
import math
import random

import sympy
from sympy.solvers.diophantine.diophantine import diop_DN

from olympiad_data.core.text_norm import RENDER_MINUS as _MINUS  # the one U+2212 definition
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.arith import fold_signs, substitute
from olympiad_data.tool_records.ops.registry import (
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    register,
)

YES_NO = ("yes", "no")
SOLVABLE = ("solution exists", "no solution")
PRIMITIVE = ("primitive triple", "not primitive")


# ---------------------------------------------------------------- shared helpers


def _verdict(cond: str, labels: tuple) -> str:
    yes, no = labels
    return R.expr(f"{yes!r} if {cond} else {no!r}")


def _int(a: R.Arg) -> int:
    v = a.atom.value
    if not v.is_Integer:
        raise NotApplicable(f"{a.atom.text!r} is not an integer")
    return int(v)


def _modulus(a: R.Arg) -> int:
    m = _int(a)
    if m < 1:
        raise NotApplicable(f"modulus {m} is not positive")
    return m


def _s(n: int) -> str:
    return f"{_MINUS}{abs(n)}" if n < 0 else str(n)


def _c(n: int) -> str:
    """An integer with thousands commas, as the generators print it."""
    return f"{_MINUS}{abs(n):,}" if n < 0 else f"{n:,}"


def _congruent(x: str, r: R.Arg, m: R.Arg) -> str:
    """`x ≡ r (mod m)` as a careful engineer writes it: `x % m == r` for a
    reduced residue, the difference form otherwise (`x ≡ 100 (mod 99)`)."""
    rv, mv = _int(r), _int(m)
    if 0 <= rv < mv:
        return f"{x} % {m.py} == {r.py}"
    return f"({R.sub(x, r.py)}) % {m.py} == 0"


def _one_letter(node: TR.Node, what: str) -> str:
    names = R.letters(node)
    if len(names) != 1:
        raise NotApplicable(f"{what} names {names or 'no letter'}, not one")
    return names[0]


def _number_print(node: TR.Node) -> str:
    """The int print of a number-only parse node (a substituted expression), a
    negative value folded into the sign before it (`(-11) ** 2 - 11`, N-38)."""
    return fold_signs(TR.python_of(node, "fraction"))


def _or_no_solution(elem: str, build):
    """An emitter of a solution set, printed as the question asks: the set, or the label `no solution` when it is
    empty (W-OPFIX 2026-11-07). Band 16 asks "or show it has no solution", "answer no solution if none do"; the
    DSL answers `no solution`, and 16.21, 16.23, 16.25 and 23.13 print that label. A set lane that printed
    `EmptySet` there (16.1, 16.24) gave the label two print forms in one band. The set is bound once and read
    twice: `S = sympy.FiniteSet(...)`, then `S if S else 'no solution'` (an empty sympy set is falsy)."""
    from olympiad_data.tool_records.ops import printer as PR

    def emit(*args) -> Prog:
        prog = build(*args)
        s = R.fresh((), "S")[0]
        fs = ast.unparse(PR.print_argument(T(f"Set[{elem}]"), ast.parse(prog.result, mode="eval").body))
        return Prog(prog.lines + (f"{s} = {fs}",), R.expr(f"{s} if {s} else 'no solution'"), consumed=prog.consumed)
    return emit


def _set_or_none_reference(reference):
    """A set reference printed as `_or_no_solution` prints it: `no solution` for the empty set."""
    def ref(*args) -> str:
        out = reference(*args)
        return "no solution" if out == "EmptySet" else out
    return ref


def _is_square_of_letter(node: TR.Node) -> bool:
    return node.kind == "pow" and node.args[0].kind == "sym" and node.args[1].kind == "int" and node.args[1].text == "2"


# ---------------------------------------------------------------- square_mod_solvable


def _square_emitters(labels: tuple) -> tuple:
    """The three shapes of "is a a square mod m", printing `labels` (positive first): the solvability labels of
    `square_mod_solvable`, or the yes/no of `is_square_residue` (8.1 asks "does residue a occur as x^2?")."""

    def any_residue(a, m) -> Prog:
        _modulus(m)
        return Prog((), _verdict(f"any(({R.sub('x ** 2', a.py)}) % {m.py} == 0 for x in range({m.py}))", labels))

    def sqrt_mod(a, m) -> Prog:
        _modulus(m)
        return Prog((), _verdict(f"sympy.sqrt_mod({a.py}, {m.py}) is not None", labels), consumed=("2",))

    def is_qr(a, m) -> Prog:
        _modulus(m)
        return Prog((), _verdict(f"sympy.is_quad_residue({a.py}, {m.py})", labels), consumed=("2",))

    return (Emitter("any over the residues", any_residue), Emitter("sqrt_mod(a, m) is not None", sqrt_mod),
            Emitter("is_quad_residue(a, m)", is_qr))


def _square_reference(a, m) -> str:
    av, mv = int(a.atom.value), int(m.atom.value)
    return SOLVABLE[0] if any((x * x - av) % mv == 0 for x in range(mv)) else SOLVABLE[1]


def _is_square_reference(a, m) -> str:
    """By another route than every emitter (N-54): the set of squares mod m, then membership of a mod m."""
    av, mv = int(a.atom.value), int(m.atom.value)
    return YES_NO[0] if av % mv in {x * x % mv for x in range(mv)} else YES_NO[1]


def _square_parity(rng: random.Random) -> R.Case:
    m = rng.randint(2, 3000)
    a = rng.randrange(m) if rng.random() < 0.8 else rng.randint(m, 3 * m)
    k = rng.randrange(4)
    if k == 0:
        return R.Case(f"Is there an integer $x$ with $x^2\\equiv {a}\\pmod{{{m}}}$?", "square_mod_solvable(n2, n3)")
    if k == 1:
        return R.Case(f"Decide whether {a} is a square residue modulo {m}.", "square_mod_solvable(n1, n2)")
    if k == 2:
        return R.Case(f"Decide whether $x^2\\equiv {a}\\pmod{{{m}}}$ has an integer solution.", "square_mod_solvable(n2, n3)")
    return R.Case(f"Is there an integer x with x^2 ≡ {a} (mod {m})? Answer solution exists or no solution.",
                  "square_mod_solvable(n2, n3)")


@register
def square_mod_solvable() -> Op:
    return Op(
        name="square_mod_solvable",
        params=(("a", T("Int")), ("m", T("Int"))),
        result_type=T("Label"),
        python_emitters=_square_emitters(SOLVABLE),
        comparator="label",
        why="whether x^2 ≡ a (mod m) `has an integer solution` (`is there an integer`, `square residue`, `decide "
            "whether`): by the definition over every residue, or the library's square root mod m",
        words=("has an integer solution", "is there an integer", "square residue", "decide whether"),
        parity=_square_parity,
        reference=_square_reference,
        module="numtheory",
    )


def _is_square_parity(rng: random.Random) -> R.Case:
    """The three 8.1 `converse_residue` templates, inside the real lanes' range (N-55: residue 0..m-1, modulus
    4-12). The parity test caps its diversity bar by this question space (`test_parity.diversity_bar`)."""
    m = rng.randint(4, 12)
    a = rng.randrange(m)
    k = rng.randrange(3)
    if k == 0:
        return R.Case(f"Is there an integer $x$ with $x^2\\equiv {a}\\pmod{{{m}}}$?", "is_square_residue(n2, n3)")
    if k == 1:
        return R.Case(f"Decide whether {a} is a square residue modulo {m}.", "is_square_residue(n1, n2)")
    return R.Case(f"Test the converse question: does residue {a} occur as $x^2$ mod {m}?", "is_square_residue(n1, n3)")


@register
def is_square_residue() -> Op:
    return Op(
        name="is_square_residue",
        params=(("a", T("Int")), ("m", T("Int"))),
        result_type=T("Label"),
        python_emitters=_square_emitters(YES_NO),
        comparator="label",
        why="the yes/no claim that a is a square mod m (`does residue` a `occur as` x^2, `is there an integer` x "
            "with x^2 ≡ a, `square residue`), answered yes or no as the question asks (8.1 `converse_residue`; "
            "the solvability labels are `square_mod_solvable`): the definition over every residue, or the "
            "library's square root mod m",
        words=("does residue", "occur as", "is there an integer", "square residue"),
        parity=_is_square_parity,
        reference=_is_square_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- linear_mod_solvable


def _linear_any(a, b, m) -> Prog:
    _modulus(m)
    return Prog((), _verdict(f"any(({R.sub(f'{a.py} * x', b.py)}) % {m.py} == 0 for x in range({m.py}))", SOLVABLE))


def _linear_gcd(lib: str):
    def build(a, b, m) -> Prog:
        _modulus(m)
        return Prog((), _verdict(f"{b.py} % {lib}({a.py}, {m.py}) == 0", SOLVABLE))
    return build


def _linear_reference(a, b, m) -> str:
    av, bv, mv = (int(x.atom.value) for x in (a, b, m))
    return SOLVABLE[0] if bv % math.gcd(av, mv) == 0 else SOLVABLE[1]


def _linear_parity(rng: random.Random) -> R.Case:
    m = rng.randint(2, 1500)
    a, b = rng.randint(1, 1500), rng.randint(0, 1500)
    if rng.random() < 0.5:
        return R.Case(f"Decide whether ${a}x\\equiv {b}\\pmod{{{_c(m)}}}$ has an integer solution.",
                      "linear_mod_solvable(n1, n2, n3)")
    return R.Case(f"Use the gcd obstruction to decide ${a}x\\equiv {b}$ mod {m}.", "linear_mod_solvable(n1, n2, n3)")


@register
def linear_mod_solvable() -> Op:
    return Op(
        name="linear_mod_solvable",
        params=(("a", T("Int")), ("b", T("Int")), ("m", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("any over the residues", _linear_any), Emitter("gcd(a, m) | b (math.gcd)", _linear_gcd("math.gcd")),
                         Emitter("gcd(a, m) | b (sympy.gcd)", _linear_gcd("sympy.gcd"))),
        comparator="label",
        why="whether a x ≡ b (mod m) has an integer solution (`decide whether`, the `gcd obstruction`): search "
            "the residues, or test gcd(a, m) | b",
        words=("decide whether", "gcd obstruction"),
        parity=_linear_parity,
        reference=_linear_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- residue_set, square_residues


def _reduce_parts(e, m) -> tuple:
    """(polynomial node, letter) of `f \\pmod{m}` (the modulus argument is its modulus) or
    of an expression span `f` with the modulus in prose (`the residue set attained by $n^2$ mod 9`)."""
    _modulus(m)
    node = e.node
    if node.kind == "reduce":
        f, mod = node.args
        if R.value(mod) != m.atom.value:
            raise NotApplicable("the modulus argument is not the reduction's modulus")
    elif e.type.name == "Expr":
        f = node
    else:
        raise NotApplicable(f"a {e.type} is no polynomial")
    return f, _one_letter(f, "the reduced expression")


def _residue_comprehension(e, m) -> Prog:
    f, v = _reduce_parts(e, m)
    return Prog((), R.expr(f"{{({R.src(f)}) % {m.py} for {v} in range({m.py})}}"))


def _residue_pow(e, m) -> Prog:
    f, v = _reduce_parts(e, m)
    if not (f.kind == "pow" and f.args[0].kind == "sym" and f.args[1].kind == "int"):
        raise NotApplicable("not a power of the letter")
    return Prog((), R.expr(f"{{pow({v}, {R.src(f.args[1])}, {m.py}) for {v} in range({m.py})}}"))


def _residue_quad(e, m) -> Prog:
    f, v = _reduce_parts(e, m)
    if not _is_square_of_letter(f):
        raise NotApplicable("not the square of the letter")
    r = R.fresh([v], "r")[0]
    return Prog((), R.expr(f"{{{r} for {r} in range({m.py}) if sympy.is_quad_residue({r}, {m.py})}}"), consumed=("2",))


def _residue_reference(e, m) -> str:
    f, v = _reduce_parts(e, m)
    fv, mv, sym = R.value(f), int(m.atom.value), sympy.Symbol(v)
    return str(sympy.FiniteSet(*{int(fv.subs(sym, n)) % mv for n in range(mv)}))


def _residue_parity(rng: random.Random) -> R.Case:
    v = rng.choice("nxk")
    m = rng.randint(2, 400)
    f = rng.choice([f"{v}^2", f"{v}^3", f"{v}^{rng.randint(2, 9)}", f"{v}^2+{v}", f"{rng.randint(2, 9)}{v}^2+{rng.randint(1, 20)}"])
    if rng.random() < 0.5:
        q = f"Find the possible residues of ${f} \\pmod{{{m}}}$."
    else:
        q = f"Compute the residue set attained by ${f}$ mod {m}."
    return R.Case(q, f"residue_set(m1, {TR.transcribe(q).numbers[-1].ref})")


@register
def residue_set() -> Op:
    return Op(
        name="residue_set",
        params=(("f", T("Any")), ("m", T("Int"))),
        result_type=T("Set[Int]"),
        python_emitters=(Emitter("{f % m for n in range(m)}", _residue_comprehension),
                         Emitter("{pow(n, k, m) for n in range(m)}", _residue_pow),
                         Emitter("residues that are quadratic residues", _residue_quad)),
        comparator="set",
        why="the `possible residues` (the `residue set attained`) of f(n) mod m over one period of n; pow for n^k; "
            "the library's quadratic-residue test for n^2",
        words=("possible residues", "residue set attained"),
        parity=_residue_parity,
        reference=_residue_reference,
        module="numtheory",
    )


def _squares_power(m) -> Prog:
    _modulus(m)
    return Prog((), R.expr(f"{{x ** 2 % {m.py} for x in range({m.py})}}"))


def _squares_pow(m) -> Prog:
    _modulus(m)
    return Prog((), R.expr(f"{{pow(x, 2, {m.py}) for x in range({m.py})}}"))


def _squares_qr(m) -> Prog:
    _modulus(m)
    return Prog((), R.expr(f"{{r for r in range({m.py}) if sympy.is_quad_residue(r, {m.py})}}"))


def _squares_sqrt_mod(m) -> Prog:
    _modulus(m)
    return Prog((), R.expr(f"{{r for r in range({m.py}) if sympy.sqrt_mod(r, {m.py}) is not None}}"))


def _squares_parity(rng: random.Random) -> R.Case:
    m = rng.randint(2, 2000)
    return R.Case(rng.choice([f"List the square residues modulo {m}.", f"Which residues modulo {m} are squares?"]),
                  "square_residues(n1)")


@register
def square_residues() -> Op:
    return Op(
        name="square_residues",
        params=(("m", T("Int")),),
        result_type=T("Set[Int]"),
        python_emitters=(Emitter("{x ** 2 % m}", _squares_power), Emitter("{pow(x, 2, m)}", _squares_pow),
                         Emitter("residues with is_quad_residue", _squares_qr),
                         Emitter("residues with a sqrt_mod", _squares_sqrt_mod)),
        comparator="set",
        why="the `square residues` modulo m (which residues `are squares`): square every residue, or keep the "
            "residues the library calls quadratic residues",
        words=("square residues", "are squares"),
        parity=_squares_parity,
        reference=lambda m: str(sympy.FiniteSet(*{x * x % int(m.atom.value) for x in range(int(m.atom.value))})),
        module="numtheory",
    )


# ---------------------------------------------------------------- congruence_solutions


def _congruence(c, m) -> tuple:
    """(letter, difference source, lhs node, rhs node) of `lhs ≡ rhs (mod m)`
    or `lhs = rhs` read mod m; for `d | f` the difference is f and m is d."""
    node = c.node
    mv = _modulus(m)
    if node.kind == "divides":
        d, f = node.args
        if d.kind != "int" or int(d.text) != mv:
            raise NotApplicable("the modulus is not the divisor")
        return _one_letter(f, "the divisibility"), R.src(f), f, None
    if node.kind == "cong" or (node.kind == "rel" and node.text == "="):
        lhs, rhs = node.args[:2]
        if node.kind == "cong" and len(node.args) == 3 and R.value(node.args[2]) != mv:
            raise NotApplicable("the modulus argument is not the congruence's modulus")
        diff = R.src(lhs) if R.is_zero(rhs) else R.sub(R.src(lhs), R.src(rhs))
        return _one_letter(TR.Node("sub", (lhs, rhs)), "the congruence"), diff, lhs, rhs
    raise NotApplicable(f"a {node.kind} span is no congruence or divisibility")


def _solutions_search(c, m) -> Prog:
    v, diff, _, _ = _congruence(c, m)
    return Prog((), R.expr(f"{{{v} for {v} in range({m.py}) if ({diff}) % {m.py} == 0}}"))


def _linear(c, m) -> tuple:
    """The written linear shape: ("ax=b", a, b) for a x ≡ b or a x = b mod m, ("an", a, None) for
    m | a n, ("a(n-r)", a, r) for m | a(n − r) and ("a(n+r)", a, r) for m | a(n + r); sources of ints."""
    node, mv = c.node, _modulus(m)
    if node.kind == "divides":
        d, f = node.args
        if d.kind != "int" or int(d.text) != mv or f.kind != "mul" or f.args[0].kind != "int" or len(f.args) != 2:
            raise NotApplicable("not m | a·n or m | a(n ± r) with the modulus as divisor")
        inner = f.args[1]
        if inner.kind == "sym":
            return "an", R.src(f.args[0]), None
        if inner.kind in ("sub", "add") and inner.args[0].kind == "sym" and inner.args[1].kind == "int":
            return f"a(n{'-' if inner.kind == 'sub' else '+'}r)", R.src(f.args[0]), R.src(inner.args[1])
        raise NotApplicable("the divided factor is not n or n ± r")
    _congruence(c, m)
    lhs, rhs = node.args[:2]
    if rhs.kind != "int" or not (lhs.kind == "mul" and len(lhs.args) == 2 and lhs.args[0].kind == "int"
                                 and lhs.args[1].kind == "sym"):
        raise NotApplicable("not a x ≡ b with a written coefficient a")
    return "ax=b", R.src(lhs.args[0]), R.src(rhs)


def _solutions_inverse(c, m) -> Prog:
    kind, a, b = _linear(c, m)
    if kind != "ax=b":
        raise NotApplicable("the inverse solves a x ≡ b")
    if math.gcd(int(a), _modulus(m)) != 1:
        raise NotApplicable("the coefficient has no inverse mod m")
    if b == "1":  # a x ≡ 1: the solution is the inverse itself
        return Prog((), R.expr(f"{{sympy.mod_inverse({a}, {m.py})}}"), consumed=("1",))
    return Prog((), R.expr(f"{{sympy.mod_inverse({a}, {m.py}) * {b} % {m.py}}}"))


def _solutions_gcd(c, m) -> Prog:
    """Divide by g = gcd(a, m): a x ≡ b has g classes when g | b (none otherwise), one class
    mod m/g lifted by k·(m/g), k < g. The textbook method for every linear shape."""
    kind, a, r = _linear(c, m)
    g, k = R.fresh(R.letters(c.node), "g", "k")
    step = f"{k} * ({m.py} // {g})"
    if kind == "ax=b" and r == "1":  # a x ≡ 1 is solvable exactly when g = 1, and then x is the inverse
        return Prog((), R.expr(f"{{pow({a}, -1, {m.py})}} if math.gcd({a}, {m.py}) == 1 else set()"), consumed=("1",))
    if kind == "ax=b":
        cls = f"pow({a} // {g}, -1, {m.py} // {g}) * ({r} // {g})"
        result = f"{{({cls} + {step}) % {m.py} for {k} in range({g})}} if {r} % {g} == 0 else set()"
    elif kind == "an":
        result = f"{{{step} for {k} in range({g})}}"
    elif kind == "a(n-r)":
        result = f"{{({r} + {step}) % {m.py} for {k} in range({g})}}"
    else:
        result = f"{{({step} - {r}) % {m.py} for {k} in range({g})}}"
    return Prog((f"{g} = math.gcd({a}, {m.py})",), R.expr(result))


def _solutions_gcdex(c, m) -> Prog:
    """The extended Euclidean algorithm (W-B3, the API map's 16.10 host): s a + t m = g, so a x ≡ b (mod m) has
    the g classes s (b / g) + k (m / g) when g | b and none otherwise. Linear `a x ≡ b` only; it carries both
    outcomes, so its shape does not tell the verdict."""
    kind, a, b = _linear(c, m)
    if kind != "ax=b":
        raise NotApplicable("gcdex solves a written a x ≡ b")
    s, g, k = R.fresh(R.letters(c.node), "s", "g", "k")
    line = f"{s}, _, {g} = sympy.gcdex({a}, {m.py})"
    if b == "1":  # a x ≡ 1: the class is s itself, and only when g = 1
        return Prog((line,), R.expr(f"{{{s} % {m.py}}} if {g} == 1 else set()"), consumed=("1",))
    cls = f"({s} * ({b} // {g}) + {k} * ({m.py} // {g})) % {m.py}"
    return Prog((line,), R.expr(f"{{{cls} for {k} in range({g})}} if {b} % {g} == 0 else set()"))


def _solutions_reference(c, m) -> str:
    node, mv = c.node, int(m.atom.value)
    if node.kind == "divides":
        f = node.args[1]
        diff = R.value(f)
    else:
        diff = R.value(node.args[0]) - R.value(node.args[1])
    sym = next(iter(diff.free_symbols))
    return str(sympy.FiniteSet(*{x for x in range(mv) if int(diff.subs(sym, x)) % mv == 0}))


def _solutions_parity(rng: random.Random) -> R.Case:
    m = rng.randint(2, 600)
    k = rng.randrange(6)
    if k == 0:
        a, b = rng.randint(1, 300), rng.randint(0, 300)
        return R.Case(f"Apply the gcd gate to ${a}x\\equiv {b}\\pmod{{{m}}}$.", "congruence_solutions(m1, n3)")
    if k == 1:
        a, b = rng.randint(1, 300), rng.randint(0, 300)
        return R.Case(f"Check whether ${a}x\\equiv {b}$ has zero, one, or many classes modulo {m}.",
                      "congruence_solutions(m1, n3)")
    if k == 2:
        a = rng.randint(2, 300)
        return R.Case(f"Solve or reject the modular equation ${a}x=1$ mod {m}.", "congruence_solutions(m1, n3)")
    if k == 3:
        a = rng.randint(1, 60)
        return R.Case(f"Lift the residue class forced by ${m}\\mid {a}n$.", "congruence_solutions(m1, n1)")
    if k == 4:
        a, r = rng.randint(1, 60), rng.randint(1, 99)
        return R.Case(f"Lift the reduced residue class from ${m}\\mid {a}(n+{r})$.", "congruence_solutions(m1, n1)")
    a, r = rng.randint(1, 60), rng.randint(0, 99)
    return R.Case(f"Solve the divisibility constraint ${m}\\mid {a}(n-{r})$ modulo {m}.", "congruence_solutions(m1, n1)")


@register
def congruence_solutions() -> Op:
    return Op(
        name="congruence_solutions",
        params=(("c", T("Any")), ("m", T("Int"))),
        result_type=T("Set[Int]"),
        python_emitters=(Emitter("residues that satisfy it", _solutions_search),
                         Emitter("divide by g = gcd(a, m), lift by m/g", _solutions_gcd),
                         Emitter("mod_inverse(a, m) * b", _solutions_inverse),
                         Emitter("gcdex(a, m): s (b / g) lifted by m / g", _solutions_gcdex)),
        comparator="set",
        why="every residue mod m that satisfies a congruence, a modular equation or a divisibility (`solve` over "
            "the residues, `lift the residue class`, the `gcd gate`); the empty set when none: search the residues, "
            "or for a linear one divide by g = gcd(a, m) and lift the class mod m/g, or the inverse when g = 1, or "
            "the Bezout coefficient s of s a + t m = g from the extended Euclidean algorithm",
        words=("solve", "lift the residue class", "gcd gate"),
        parity=_solutions_parity,
        reference=_solutions_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- square_roots_mod


def _square_congruence(c, m) -> tuple:
    """(letter, a source, reduced) of x^2 ≡ a (mod m)."""
    v, _, lhs, rhs = _congruence(c, m)
    if rhs is None or not _is_square_of_letter(lhs) or rhs.kind != "int":
        raise NotApplicable("not x^2 ≡ a")
    return v, R.src(rhs), int(rhs.text) < _modulus(m)


def _roots_search(c, m) -> Prog:
    v, a, _ = _square_congruence(c, m)
    return Prog((), R.expr(f"{{{v} for {v} in range({m.py}) if ({R.sub(f'{v} ** 2', a)}) % {m.py} == 0}}"))


def _roots_pow(c, m) -> Prog:
    v, a, reduced = _square_congruence(c, m)
    target = a if reduced else f"{a} % {m.py}"
    return Prog((), R.expr(f"{{{v} for {v} in range({m.py}) if pow({v}, 2, {m.py}) == {target}}}"))


def _roots_sqrt_mod(c, m) -> Prog:
    _, a, _ = _square_congruence(c, m)
    return Prog((), f"sympy.sqrt_mod({a}, {m.py}, all_roots=True)", consumed=("2",))


def _roots_quadratic_congruence(c, m) -> Prog:
    """x^2 ≡ a (mod m) is the quadratic congruence 1 x^2 + 0 x − a ≡ 0 (W-B3, the API map's 16.1 host)."""
    _, a, _ = _square_congruence(c, m)
    return Prog((), f"sympy.quadratic_congruence(1, 0, {'0' if a == '0' else '-' + a}, {m.py})", consumed=("2",))


def _roots_parity(rng: random.Random) -> R.Case:
    m = rng.randint(2, 900)
    a = rng.randrange(m) if rng.random() < 0.85 else rng.randint(m, 3 * m)
    k = rng.randrange(3)
    if k == 0:
        return R.Case(f"Solve $x^2 \\equiv {a} \\pmod{{{m}}}$, or show it has no solution.", "square_roots_mod(m1, n3)")
    if k == 1:
        return R.Case(f"Find every $x$ with $x^2 \\equiv {a} \\pmod{{{m}}}$, or show the congruence is unsolvable.",
                      "square_roots_mod(m2, n3)")
    return R.Case(f"Is {a} a quadratic residue modulo {m}? Solve $x^2 \\equiv {a} \\pmod{{{m}}}$ or prove none exists.",
                  "square_roots_mod(m1, n5)")


@register
def square_roots_mod() -> Op:
    return Op(
        name="square_roots_mod",
        params=(("c", T("Any")), ("m", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("residues whose square differs by a multiple of m", _or_no_solution("Int", _roots_search)),
                         Emitter("residues with pow(x, 2, m) == a", _or_no_solution("Int", _roots_pow)),
                         Emitter("sqrt_mod(a, m, all_roots=True)", _or_no_solution("Int", _roots_sqrt_mod)),
                         Emitter("quadratic_congruence(1, 0, -a, m)",
                                 _or_no_solution("Int", _roots_quadratic_congruence))),
        comparator="set",
        why="every square root of a mod m, the residues x with x^2 ≡ a (`solve` it, or show it has `no solution`, "
            "the label printed when there is none): search the residues, test each square by pow, the library's square roots mod m, or the library's "
            "solver of the quadratic congruence x^2 − a ≡ 0. A DSL answer may "
            "restate the modulus (16.1 `{1, 3} mod 4`); the compiler reads it only when the suffix is m (`restates`)",
        words=("solve", "no solution"),
        parity=_roots_parity,
        reference=_set_or_none_reference(_solutions_reference),
        module="numtheory",
        restates=(("mod", "m"),),
    )


# ---------------------------------------------------------------- gcd_on_class, gcd_on_class_is


def _gcd_period(lib: str, a, b, r, m) -> str:
    """The set of gcd(n + a, n + b) over one period of the class n ≡ r (mod m), as a set comprehension
    (strategy.md §9 F-1). gcd(n + a, n + b) = gcd(n + a, b − a) depends only on n mod (b − a), so the b − a members
    r, r + m, ..., below m·(b − a) cover every case of the class. Every given is written: the representative is
    the start, the modulus the step, and b − a the number of members (L30: v1 checked n = r alone and dropped m,
    so it checked one member, not the class the question states)."""
    av, bv, rv, mv = _int(a), _int(b), _int(r), _modulus(m)
    if av == bv:
        raise NotApplicable("n + a twice: the gcd is n + a, not fixed on a class")
    if not 0 <= rv < mv:
        raise NotApplicable(f"the representative {rv} is not reduced mod {mv}: range(r, m·(b − a), m) would skip members")
    gap = R.sub(b.py, a.py) if av < bv else R.sub(a.py, b.py)
    return (f"{{{lib}({R.plus('n', a.py)}, {R.plus('n', b.py)}) "
            f"for n in range({r.py}, {m.py} * ({gap}), {m.py})}}")


def _gcd_class(lib: str):
    def build(a, b, r, m) -> Prog:
        """The one gcd of the class: the set over one period unpacked into one name, which raises unless the
        class has exactly one gcd, the value the question states is fixed."""
        g = R.fresh((), "g")[0]
        return Prog((f"({g},) = {_gcd_period(lib, a, b, r, m)}",), g)
    return build


def _gcd_values(a, b, r, m) -> set:
    av, bv, rv, mv = (int(x.atom.value) for x in (a, b, r, m))
    period = mv * max(1, abs(bv - av))
    return {math.gcd(n + av, n + bv) for n in range(rv, rv + period, mv)}


def _gcd_class_reference(a, b, r, m) -> str:
    values = _gcd_values(a, b, r, m)
    if len(values) != 1:
        raise ValueError(f"the gcd is not fixed on the class: {sorted(values)}")
    return str(values.pop())


def _fixed_gcd_instance(rng: random.Random) -> tuple:
    while True:
        a = rng.randint(1, 200)
        b = a + rng.randint(1, 30)
        m = rng.randint(2, 40)
        r = rng.randrange(m)
        vals = {math.gcd(n + a, n + b) for n in range(r, r + m * (b - a), m)}
        if len(vals) == 1:
            return a, b, r, m, vals.pop()


def _gcd_class_parity(rng: random.Random) -> R.Case:
    a, b, r, m, _ = _fixed_gcd_instance(rng)
    return R.Case(f"Find the fixed gcd of $n+{a}$ and $n+{b}$ when $n \\equiv {r} \\pmod{{{m}}}$.", "gcd_on_class(n1, n2, n3, n4)")


_GCD_LIBS = (Emitter("math.gcd over one period, unpacked", _gcd_class("math.gcd")),
             Emitter("sympy.igcd over one period, unpacked", _gcd_class("sympy.igcd")),
             Emitter("sympy.gcd over one period, unpacked", _gcd_class("sympy.gcd")))


@register
def gcd_on_class() -> Op:
    return Op(
        name="gcd_on_class",
        params=(("a", T("Int")), ("b", T("Int")), ("r", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=_GCD_LIBS,
        comparator="int",
        why="the `fixed gcd` of n + a and n + b on the class n ≡ r (mod m): the set of gcds over one period of the "
            "class (gcd(n + a, n + b) depends only on n mod b − a), unpacked into its one value, the value the "
            "question states is fixed",
        words=("fixed gcd",),
        parity=_gcd_class_parity,
        reference=_gcd_class_reference,
        module="numtheory",
    )


def _gcd_is(lib: str):
    def build(g, a, b, r, m) -> Prog:
        """The claim "the gcd is g on the class": the set over one period equals {g}."""
        return Prog((), _verdict(f"{_gcd_period(lib, a, b, r, m)} == {{{g.py}}}", YES_NO))
    return build


def _gcd_is_reference(g, a, b, r, m) -> str:
    values = _gcd_values(a, b, r, m)
    return YES_NO[0] if values == {int(g.atom.value)} else YES_NO[1]


def _split_gcd_instance(rng: random.Random) -> tuple:
    """A class whose gcd is NOT fixed, and g its gcd at the representative: the claim is false on the class
    though it holds at n = r, so a program that checks the representative alone answers it wrong (W-OPFIX)."""
    while True:
        a = rng.randint(1, 200)
        b = a + rng.randint(2, 30)
        m = rng.randint(2, 40)
        r = rng.randrange(m)
        if len({math.gcd(n + a, n + b) for n in range(r, r + m * (b - a), m)}) > 1:
            return a, b, r, m, math.gcd(r + a, r + b)


def _gcd_is_parity(rng: random.Random) -> R.Case:
    if rng.random() < 0.25:
        a, b, r, m, g = _split_gcd_instance(rng)
    else:
        a, b, r, m, g = _fixed_gcd_instance(rng)
        if rng.random() < 0.5:
            g = rng.choice([x for x in (1, 2, 3, 4, 5, 6, 7, 8, g + 1) if x != g])
    return R.Case(f"Accept or reject gcd {g} for $n+{a}$ and $n+{b}$ when $n \\equiv {r} \\pmod{{{m}}}$.",
                  "gcd_on_class_is(n1, n2, n3, n4, n5)")


@register
def gcd_on_class_is() -> Op:
    return Op(
        name="gcd_on_class_is",
        params=(("g", T("Int")), ("a", T("Int")), ("b", T("Int")), ("r", T("Int")), ("m", T("Int"))),
        result_type=T("Label"),
        python_emitters=tuple(Emitter(e.key.replace(", unpacked", " == {g}"), _gcd_is(lib))
                              for e, lib in zip(_GCD_LIBS, ("math.gcd", "sympy.igcd", "sympy.gcd"))),
        comparator="label",
        why="`accept or reject` the claim that gcd(n + a, n + b) is g on the class n ≡ r (mod m): the set of gcds "
            "over one period of the class (gcd(n + a, n + b) depends only on n mod b − a) compared with {g}",
        words=("accept or reject",),
        parity=_gcd_is_parity,
        reference=_gcd_is_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- CRT


def _crt_lists(pairs: list) -> tuple:
    return "[" + ", ".join(m.py for _, m in pairs) + "]", "[" + ", ".join(r.py for r, _ in pairs) + "]"


def _crt_names(pairs: list) -> tuple:
    for r, m in pairs:
        _int(r), _modulus(m)
    return R.fresh((), "M", "c")


def _pairwise_coprime(pairs: list) -> bool:
    """Pairwise coprime moduli: their product is their lcm."""
    mods = [int(m.atom.value) for _, m in pairs]
    return math.prod(mods) == math.lcm(*mods)


def _merge_crt(*args) -> Prog:
    """`crt` assumes pairwise coprime moduli; for those its modulus is the product, which is the lcm, and its residue
    the least one, so it prints the class as it returns it. For moduli that share a factor it can return the product
    and an unreduced residue (`crt([8, 12], [0, 4])` is `(64, 96)`, C-2): that is `solve_congruence`'s job, so this
    emitter steps aside there (W-LIBFIRST: the old `c[0] % M` repair taught a call outside its contract)."""
    pairs = list(zip(args[::2], args[1::2]))
    _crt_names(pairs)
    if not _pairwise_coprime(pairs):
        raise NotApplicable("the moduli share a factor: crt assumes coprime moduli (C-2), solve_congruence merges them")
    mods, rems = _crt_lists(pairs)
    return Prog((), R.expr(f"sympy.ntheory.modular.crt({mods}, {rems})"))


def _merge_congruence(*args) -> Prog:
    """`solve_congruence((r1, m1), (r2, m2), ...)` returns the least residue and the lcm, or None when two congruences
    conflict. Coprime moduli always merge, so the program prints the class with no branch (a `no solution` branch
    there is dead, N-11); moduli that share a factor carry the label branch."""
    pairs = list(zip(args[::2], args[1::2]))
    _, res = _crt_names(pairs)
    call = f"sympy.ntheory.modular.solve_congruence({', '.join(f'({r.py}, {m.py})' for r, m in pairs)})"
    if _pairwise_coprime(pairs):
        return Prog((), R.expr(call))
    return Prog((f"{res} = {call}",), R.expr(f"{res} if {res} is not None else 'no solution'"))


def _merge_reference(*args) -> str:
    vals = [int(a.atom.value) for a in args]
    pairs = list(zip(vals[::2], vals[1::2]))
    big = math.lcm(*(m for _, m in pairs))
    hit = next((x for x in range(big) if all((x - r) % m == 0 for r, m in pairs)), None)
    return "no solution" if hit is None else str((hit, big))


def _crt_system(rng: random.Random, k: int) -> list:
    """k congruences (r, m): a third with pairwise coprime moduli (16.7 `two_modulus_crt`: 7 and 9, 101 and 7; the
    only draws `crt` serves), the rest with moduli that share factors, half of those compatible."""
    if rng.random() < 1 / 3:
        while True:
            mods = [rng.randint(2, 120) for _ in range(k)]
            if math.prod(mods) == math.lcm(*mods):
                return [(rng.randrange(m), m) for m in mods]
    base = rng.choice([2, 3, 4, 5, 6, 10, 12])
    mods = [base * rng.randint(1, 30) for _ in range(k)]
    if rng.random() < 0.5:
        x = rng.randint(0, math.lcm(*mods))
        return [(x % m, m) for m in mods]
    return [(rng.randrange(m), m) for m in mods]


def _merge2_parity(rng: random.Random) -> R.Case:
    (r1, m1), (r2, m2) = _crt_system(rng, 2)
    k = rng.randrange(4)
    if k == 0:
        return R.Case(f"Merge $x \\equiv {r1} \\pmod{{{m1}}}$ and $x \\equiv {r2} \\pmod{{{m2}}}$.", "crt_merge(n1, n2, n3, n4)")
    if k == 1:
        return R.Case(f"Merge the congruence pair ({r1} mod {m1}, {r2} mod {m2}).", "crt_merge(n1, n2, n3, n4)")
    if k == 2:
        return R.Case(f"Use the shared-gcd CRT gate to merge $x\\equiv {r1}$ mod {m1} and $x\\equiv {r2}$ mod {m2}.",
                      "crt_merge(n1, n2, n3, n4)")
    return R.Case(f"Check whether $x\\equiv {r1}$ and $x\\equiv {r2}$ modulo {m1} are compatible.", "crt_merge(n1, n3, n2, n3)")


def _merge3_parity(rng: random.Random) -> R.Case:
    (r1, m1), (r2, m2), (r3, m3) = _crt_system(rng, 3)
    if rng.random() < 0.5:
        return R.Case(f"Find all x with $x\\equiv {r1}\\pmod{{{m1}}}$, $x\\equiv {r2}\\pmod{{{m2}}}$, $x\\equiv {r3}\\pmod{{{m3}}}$, "
                      "as one residue class, or show there is none.", "crt_merge3(n1, n2, n3, n4, n5, n6)")
    return R.Case(f"Solve the system x ≡ {r1} (mod {m1}), x ≡ {r2} (mod {m2}), x ≡ {r3} (mod {m3}). Give the combined "
                  "class x mod M, or no solution.", "crt_merge3(n1, n2, n3, n4, n5, n6)")


_MERGE_WHY = ("`merge` congruences into one residue class (x, M), M the lcm of the moduli, or report `no solution` "
              "(`CRT`): the library's crt where the moduli are pairwise coprime (its contract; for moduli that share a "
              "factor it can return their product, C-2), or solve_congruence, which merges any moduli")


@register
def crt_merge() -> Op:
    return Op(
        name="crt_merge",
        params=(("r1", T("Int")), ("m1", T("Int")), ("r2", T("Int")), ("m2", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("crt, pairwise coprime moduli", _merge_crt), Emitter("solve_congruence", _merge_congruence)),
        comparator="expr",
        why=_MERGE_WHY + "; two congruences",
        words=("merge", "no solution", "CRT"),
        parity=_merge2_parity,
        reference=_merge_reference,
        module="numtheory",
    )


@register
def crt_merge3() -> Op:
    return Op(
        name="crt_merge3",
        params=tuple((f"{p}{i}", T("Int")) for i in (1, 2, 3) for p in ("r", "m")),
        result_type=T("Label"),
        python_emitters=(Emitter("crt, pairwise coprime moduli", _merge_crt), Emitter("solve_congruence", _merge_congruence)),
        comparator="expr",
        why=_MERGE_WHY + "; three congruences (`one residue class`, `combined class`)",
        words=("merge", "no solution", "one residue class", "combined class"),
        parity=_merge3_parity,
        reference=_merge_reference,
        module="numtheory",
    )


def _solvable_any(r1, m1, r2, m2) -> Prog:
    _crt_names([(r1, m1), (r2, m2)])
    cond = f"{_congruent('x', r1, m1)} and {_congruent('x', r2, m2)}"
    return Prog((), _verdict(f"any({cond} for x in range(math.lcm({m1.py}, {m2.py})))", SOLVABLE))


def _solvable_gcd(r1, m1, r2, m2) -> Prog:
    _crt_names([(r1, m1), (r2, m2)])
    return Prog((), _verdict(f"({R.sub(r1.py, r2.py)}) % math.gcd({m1.py}, {m2.py}) == 0", SOLVABLE))


def _solvable_crt(r1, m1, r2, m2) -> Prog:
    _crt_names([(r1, m1), (r2, m2)])
    return Prog((), _verdict(f"sympy.ntheory.modular.crt([{m1.py}, {m2.py}], [{r1.py}, {r2.py}]) is not None", SOLVABLE))


def _solvable_parity(rng: random.Random) -> R.Case:
    (r1, m1), (r2, m2) = _crt_system(rng, 2)
    if rng.random() < 0.5:
        return R.Case(f"Decide whether the system $x\\equiv {r1}\\pmod{{{m1}}}$, $x\\equiv {r2}\\pmod{{{m2}}}$ has an integer "
                      "solution.", "crt_solvable(n1, n2, n3, n4)")
    return R.Case(f"Reject the CRT system $x\\equiv {r1}$ mod {m1}, $x\\equiv {r2}$ mod {m2}.", "crt_solvable(n1, n2, n3, n4)")


@register
def crt_solvable() -> Op:
    return Op(
        name="crt_solvable",
        params=(("r1", T("Int")), ("m1", T("Int")), ("r2", T("Int")), ("m2", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("any over one lcm", _solvable_any), Emitter("gcd(m1, m2) | r1 - r2", _solvable_gcd),
                         Emitter("crt(...) is not None", _solvable_crt)),
        comparator="label",
        why="whether a `CRT system` of two congruences has an integer solution (`decide whether`): search one lcm, "
            "the gcd condition, or the library's crt",
        words=("CRT system", "decide whether"),
        parity=_solvable_parity,
        reference=lambda r1, m1, r2, m2: SOLVABLE[0] if (int(r1.atom.value) - int(r2.atom.value)) % math.gcd(
            int(m1.atom.value), int(m2.atom.value)) == 0 else SOLVABLE[1],
        module="numtheory",
    )


def _then_crt(r1, m1, r2, m2, k, m) -> Prog:
    _crt_names([(r1, m1), (r2, m2)])
    _modulus(m)
    x = f"sympy.ntheory.modular.crt([{m1.py}, {m2.py}], [{r1.py}, {r2.py}])[0] % math.lcm({m1.py}, {m2.py})"
    return Prog((), R.expr(f"pow({x}, {k.py}, {m.py})"))


def _then_search(r1, m1, r2, m2, k, m) -> Prog:
    _crt_names([(r1, m1), (r2, m2)])
    _modulus(m)
    cond = f"{_congruent('x', r1, m1)} and {_congruent('x', r2, m2)}"
    return Prog((), R.expr(f"pow(next(x for x in itertools.count() if {cond}), {k.py}, {m.py})"))


def _then_reference(r1, m1, r2, m2, k, m) -> str:
    a, b, c, d, e, f = (int(x.atom.value) for x in (r1, m1, r2, m2, k, m))
    x = next(x for x in range(math.lcm(b, d)) if (x - a) % b == 0 and (x - c) % d == 0)
    return str(pow(x, e, f))


def _then_parity(rng: random.Random) -> R.Case:
    while True:
        m1, m2 = rng.randint(2, 40), rng.randint(2, 40)
        if math.gcd(m1, m2) == 1:
            break
    r1, r2, k, m = rng.randrange(m1), rng.randrange(m2), rng.randint(2, 500), rng.randint(2, 200)
    if rng.random() < 0.5:
        return R.Case(f"Let x be the least natural number with $x\\equiv {r1}\\pmod{{{m1}}}$ and $x\\equiv {r2}\\pmod{{{m2}}}$. "
                      f"Compute x^{k} mod {m}.", "crt_then_power(n1, n2, n3, n4, n5, n6)")
    return R.Case(f"For the least natural x with x ≡ {r1} (mod {m1}) and x ≡ {r2} (mod {m2}), find x^{k} mod {m}.",
                  "crt_then_power(n1, n2, n3, n4, n5, n6)")


@register
def crt_then_power() -> Op:
    return Op(
        name="crt_then_power",
        params=(("r1", T("Int")), ("m1", T("Int")), ("r2", T("Int")), ("m2", T("Int")), ("k", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("crt reduced mod the lcm, then pow", _then_crt), Emitter("least x by search, then pow", _then_search)),
        comparator="int",
        why="`the least natural` x in a CRT class, then x^k `mod` m: the library's crt (reduced mod the lcm) or a "
            "search from 0, then three-argument pow",
        words=("the least natural", "mod"),
        parity=_then_parity,
        reference=_then_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- valuations and divisibility


def _nonzero(e) -> None:
    if e.atom.value == 0:
        raise NotApplicable("0 has no finite valuation: sympy.multiplicity raises on it, and a branch on the literal "
                            "0 is dead in every filled program (N-35)")


def _prime(p) -> int:
    pv = _int(p)
    if not sympy.isprime(pv):
        raise NotApplicable(f"{pv} is not a prime")
    return pv


def _paren(src: str) -> str:
    """`src` as an operand of `%` (a product or sum in parentheses)."""
    node = ast.parse(src, mode="eval").body
    return src if type(node).__name__ in {"Constant", "Name", "Call"} else f"({src})"


def _val_multiplicity(p, e) -> Prog:
    _prime(p), _nonzero(e)
    return Prog((), f"sympy.multiplicity({p.py}, {e.py})")


def _factorable(e) -> None:
    """Factoring the whole number is the program only while it finishes: not applicable above
    10^24, where one large prime pair can keep factorint past the sandbox's 10 s
    (16.2 `99^{100} - 1` timed out); the valuation shapes need no factorization."""
    _nonzero(e)
    if abs(R.value(e.node)) > 10 ** 24:
        raise NotApplicable("too large to factor in the sandbox's time")


def _val_factorint(p, e) -> Prog:
    _prime(p), _factorable(e)
    return Prog((), f"sympy.factorint({e.py}).get({p.py}, 0)")


def _val_search(p, e) -> Prog:
    _prime(p), _nonzero(e)
    return Prog((), R.expr(f"next(k for k in itertools.count() if {_paren(e.py)} % {p.py} ** (k + 1) != 0)"))


def _val_reference(p, e) -> str:
    return str(sympy.multiplicity(int(p.atom.value), e.atom.value))


def _power_product(rng: random.Random) -> tuple:
    """(span text, value) of a product of one or two powers."""
    terms = [(rng.randint(2, 3000), rng.randint(1, 5)) for _ in range(rng.randint(1, 2))]
    return "\\cdot".join(f"{_c(b)}^{{{k}}}" for b, k in terms), math.prod(b ** k for b, k in terms)


def _val_parity(rng: random.Random) -> R.Case:
    p = rng.choice([2, 3, 5, 7, 11, 13])
    k = rng.randrange(3)
    if k == 0:
        span, _ = _power_product(rng)
        return R.Case(f"Compute the {p}-adic valuation of ${span}$.", "valuation(n1, m1)")
    n = p ** rng.randint(0, 12) * rng.randint(1, 500)  # never 0: v_p(0) has no program (see _nonzero)
    if k == 1:
        return R.Case(f"Find the {p}-adic valuation v_{p}({n}); answer undefined when no finite valuation exists.",
                      "valuation(n1, n3)")
    return R.Case(f"Compute v_{p}({n}), the exponent of {p} in {n}, or answer undefined if it has no finite value.",
                  "valuation(n1, n2)")


@register
def valuation() -> Op:
    return Op(
        name="valuation",
        params=(("p", T("Int")), ("e", T("Expr"))),
        result_type=T("Expr"),
        python_emitters=(Emitter("sympy.multiplicity(p, n)", _val_multiplicity),
                         Emitter("factorint(n).get(p, 0)", _val_factorint),
                         Emitter("least k with p^(k+1) ∤ n", _val_search)),
        comparator="expr",
        why="the `p-adic valuation` v_p(n) of n ≠ 0, `the exponent of` p in n: the library's multiplicity, the "
            "prime's exponent in the factorization, or the least k with p^(k+1) not dividing n",
        words=("p-adic valuation", "the exponent of"),
        parity=_val_parity,
        reference=_val_reference,
        module="numtheory",
    )


UNDEFINED = "undefined"


def _int_number(e) -> int:
    """A nonnegative integer argument (a number the question writes, not an expression to evaluate)."""
    v = e.atom.value
    if not getattr(v, "is_Integer", False) or v < 0:
        raise NotApplicable(f"{e.atom.text!r} is not a nonnegative integer")
    return int(v)


def _vu_multiplicity(p, e) -> Prog:
    """n ≠ 0: the library call (it raises on 0, so it steps aside there; a branch on the literal is N-35)."""
    _prime(p)
    if _int_number(e) == 0:
        raise NotApplicable("sympy.multiplicity raises on 0")
    return Prog((), f"sympy.multiplicity({p.py}, {e.py})")


def _vu_search(p, e) -> Prog:
    """The least k with p^(k+1) ∤ n, searched below n (v_p(n) < n for n ≥ 1); no such k: undefined (n = 0,
    which every power of p divides, gives an empty search)."""
    _prime(p), _int_number(e)
    return Prog((), R.expr(f"next((k for k in range({e.py}) if {e.py} % {p.py} ** (k + 1) != 0), {UNDEFINED!r})"))


def _vu_quotient(p, e) -> Prog:
    """The same search by repeated division: the least k with n // p^k not divisible by p."""
    _prime(p), _int_number(e)
    return Prog((), R.expr(f"next((k for k in range({e.py}) if {e.py} // {p.py} ** k % {p.py} != 0), {UNDEFINED!r})"))


def _vu_reference(p, e) -> str:
    """By the factorization (no emitter factors): the prime's exponent, or undefined at 0."""
    n = int(e.atom.value)
    return UNDEFINED if n == 0 else str(sympy.factorint(n).get(int(p.atom.value), 0))


def _vu_parity(rng: random.Random) -> R.Case:
    """The three 16.19 templates inside their range (N-55): p in {2, 3, 5, 7, 11}, n = p^j * c up to ~20,000,
    and n = 0 (the lane's lesson: every power of p divides 0)."""
    p = rng.choice([2, 3, 5, 7, 11])
    n = 0 if rng.random() < 0.3 else p ** rng.randint(0, 6) * rng.randint(1, 60)
    k = rng.randrange(3)
    if k == 0:
        return R.Case(f"Find the {p}-adic valuation v_{p}({n}); answer undefined when no finite valuation exists.",
                      "valuation_or_undefined(n1, n3)")
    if k == 1:
        return R.Case(f"Compute v_{p}({n}), the exponent of {p} in {n}, or answer undefined if it has no finite value.",
                      "valuation_or_undefined(n1, n2)")
    return R.Case(f"What is the largest k with {p}^k dividing {n}? Answer undefined if every power of {p} divides it.",
                  "valuation_or_undefined(n1, n2)")


@register
def valuation_or_undefined() -> Op:
    return Op(
        name="valuation_or_undefined",
        params=(("p", T("Int")), ("e", T("Expr"))),
        result_type=T("Label"),
        python_emitters=(Emitter("sympy.multiplicity(p, n), n ≠ 0", _vu_multiplicity),
                         Emitter("least k < n with p^(k+1) ∤ n, else undefined", _vu_search),
                         Emitter("least k < n with p ∤ n // p^k, else undefined", _vu_quotient)),
        comparator="label",
        why="the p-adic valuation of a nonnegative integer n, or `undefined` when `every power` of p divides n "
            "(n = 0; 16.19 asks `the largest k with` p^k dividing n, `answer undefined`): the library's "
            "multiplicity for n ≠ 0, or the least k with p^(k+1) not dividing n searched below n, which finds "
            "none at 0",
        words=("undefined", "every power", "the largest k with", "answer undefined"),
        parity=_vu_parity,
        reference=_vu_reference,
        module="numtheory",
    )


def _prime_power(d) -> tuple:
    node = d.node if d.atom is not None and hasattr(d.atom, "node") else None
    if node is None or node.kind != "pow" or node.args[0].kind != "int" or node.args[1].kind != "int":
        raise NotApplicable("the divisor is not written as a prime power p^k")
    p = int(node.args[0].text)
    if not sympy.isprime(p):
        raise NotApplicable(f"{p} is not a prime")
    return R.src(node.args[0]), R.src(node.args[1])


def _divides_mod(d, e) -> Prog:
    return Prog((), _verdict(f"{_paren(e.py)} % {_paren(d.py)} == 0", YES_NO))


def _divides_multiplicity(d, e) -> Prog:
    p, k = _prime_power(d)
    _nonzero(e)
    return Prog((), _verdict(f"sympy.multiplicity({p}, {e.py}) >= {k}", YES_NO))


def _divides_factorint(d, e) -> Prog:
    p, k = _prime_power(d)
    _factorable(e)
    return Prog((), _verdict(f"sympy.factorint({e.py}).get({p}, 0) >= {k}", YES_NO))


def _divides_parity(rng: random.Random) -> R.Case:
    p = rng.choice([2, 3, 5, 7])
    span, value = _power_product(rng)
    k = sympy.multiplicity(p, value) + rng.choice([-1, 0, 0, 1])
    return R.Case(f"Decide whether ${p}^{{{max(k, 1)}}}$ divides ${span}$.", "divides(m1, m2)")


@register
def divides() -> Op:
    return Op(
        name="divides",
        params=(("d", T("Expr")), ("e", T("Expr"))),
        result_type=T("Label"),
        python_emitters=(Emitter("e % d == 0", _divides_mod), Emitter("multiplicity(p, e) >= k", _divides_multiplicity),
                         Emitter("factorint(e).get(p, 0) >= k", _divides_factorint)),
        comparator="label",
        why="`decide whether` d `divides` e: the remainder, or for a prime power d = p^k the valuation of e at p",
        words=("decide whether", "divides"),
        parity=_divides_parity,
        reference=lambda d, e: YES_NO[0] if e.atom.value % d.atom.value == 0 else YES_NO[1],
        module="numtheory",
    )


def _at_least_multiplicity(p, e, k) -> Prog:
    _prime(p), _nonzero(e)
    return Prog((), _verdict(f"sympy.multiplicity({p.py}, {e.py}) >= {k.py}", YES_NO))


def _at_least_mod(p, e, k) -> Prog:
    _prime(p)
    return Prog((), _verdict(f"{_paren(e.py)} % {p.py} ** {k.py} == 0", YES_NO))


def _at_least_factorint(p, e, k) -> Prog:
    _prime(p), _factorable(e)
    return Prog((), _verdict(f"sympy.factorint({e.py}).get({p.py}, 0) >= {k.py}", YES_NO))


def _at_least_parity(rng: random.Random) -> R.Case:
    p = rng.choice([2, 3, 5, 7])
    span, value = _power_product(rng)
    k = max(1, sympy.multiplicity(p, value) + rng.choice([-1, 0, 1]))
    return R.Case(f"Compare the {p}-adic exponent of ${span}$ with {k}.", "valuation_at_least(n1, m1, n_last)")


def _at_least_case(rng: random.Random) -> R.Case:
    c = _at_least_parity(rng)
    n_last = len(TR.transcribe(c.question).numbers)
    return R.Case(c.question, c.op_line.replace("n_last", f"n{n_last}"))


@register
def valuation_at_least() -> Op:
    return Op(
        name="valuation_at_least",
        params=(("p", T("Int")), ("e", T("Expr")), ("k", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("multiplicity(p, e) >= k", _at_least_multiplicity), Emitter("e % p ** k == 0", _at_least_mod),
                         Emitter("factorint(e).get(p, 0) >= k", _at_least_factorint)),
        comparator="label",
        why="whether the `p-adic exponent` of e reaches k (`use valuations` to test p^k | e): the valuation, or the "
            "remainder mod p^k",
        words=("p-adic exponent", "use valuations"),
        parity=_at_least_case,
        reference=lambda p, e, k: YES_NO[0] if sympy.multiplicity(int(p.atom.value), e.atom.value) >= int(k.atom.value)
        else YES_NO[1],
        module="numtheory",
    )


# ---------------------------------------------------------------- divides_at_class, residue_at_class


def _class_parts(d) -> tuple:
    node = d.node
    if node.kind != "divides":
        raise NotApplicable("not `d | f(n)`")
    dv, f = node.args
    if dv.kind != "int":
        raise NotApplicable("the divisor is not a number")
    return R.src(dv), f, _one_letter(f, "the divided expression")


def _check_class(dv: str, m) -> None:
    """d | m makes the representative decide the class. The program writes m only through d (8.5 and 8.10 state
    m = d); a draw whose m is another multiple of d drops m, which L30 refuses (W-OPFIX: m is a given, never
    consumed)."""
    if _modulus(m) % int(dv):
        raise NotApplicable("the class modulus is not a multiple of the divisor: f(n) mod d is not fixed on the class")


def _at_class_inline(d, r, m) -> Prog:
    dv, f, v = _class_parts(d)
    _check_class(dv, m)
    fr = _number_print(substitute(f, {v: r.atom}))
    return Prog((), _verdict(f"{_paren(fr)} % {dv} == 0", YES_NO))


def _at_class_subs(d, r, m) -> Prog:
    dv, f, v = _class_parts(d)
    _check_class(dv, m)
    return Prog((), _verdict(f"({R.src(f)}).subs({v}, {r.py}) % {dv} == 0", YES_NO))


def _at_class_mod(d, r, m) -> Prog:
    dv, f, v = _class_parts(d)
    _check_class(dv, m)
    return Prog((), _verdict(f"sympy.Mod({R.src(f)}, {dv}).subs({v}, {r.py}) == 0", YES_NO))


def _at_class_reference(d, r, m) -> str:
    dv, f, v = _class_parts(d)
    value = R.value(f).subs(sympy.Symbol(v), int(r.atom.value))
    return YES_NO[0] if int(value) % int(dv) == 0 else YES_NO[1]


def _at_class_parity(rng: random.Random) -> R.Case:
    d = rng.randint(2, 100)
    a, s = rng.randint(1, 30), rng.randint(0, 99)
    r = rng.randrange(d) if rng.random() < 0.6 else (s + rng.choice([0, d // max(1, math.gcd(a, d))])) % d
    k = rng.randrange(3)
    if k == 0:
        return R.Case(f"Verify that $n\\equiv {r}\\pmod{{{d}}}$ satisfies ${d}\\mid {a}(n-{s})$.", "divides_at_class(m2, n1, n2)")
    if k == 1:
        return R.Case(f"Is ${d}\\mid {a}(n-{s})$ true for every $n\\equiv {r}\\pmod{{{d}}}$?", "divides_at_class(m1, n4, n5)")
    return R.Case(f"Confirm the allowed residue {r} for ${d}\\mid {a}(n-{s})$ modulo {d}.", "divides_at_class(m1, n1, n5)")


@register
def divides_at_class() -> Op:
    return Op(
        name="divides_at_class",
        params=(("d", T("Divides")), ("r", T("Int")), ("m", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("the class representative written in", _at_class_inline),
                         Emitter(".subs(n, r)", _at_class_subs), Emitter("sympy.Mod(f, d).subs(n, r)", _at_class_mod)),
        comparator="label",
        why="`verify` that d | f(n) holds on the class n ≡ r (mod m) (`true for every`, the `allowed residue`): f(n) "
            "mod d depends only on n mod d, and d divides m, so the representative r decides",
        words=("verify", "true for every", "allowed residue"),
        parity=_at_class_parity,
        reference=_at_class_reference,
        module="numtheory",
    )


def _poly_of(f) -> tuple:
    """(expression node, modulus node or None, letter) of an `Expr` span or a `Reduce` span `f \\pmod{m}`."""
    node = f.node
    if node.kind == "reduce":
        return node.args[0], node.args[1], _one_letter(node.args[0], "the reduced expression")
    if f.type.name != "Expr":
        raise NotApplicable(f"a {f.type} is no polynomial")
    return node, None, _one_letter(node, "the expression")


def _residue_class(f, r, m) -> tuple:
    e, mod, v = _poly_of(f)
    _modulus(m)
    if mod is not None and R.value(mod) != m.atom.value:
        raise NotApplicable("the modulus argument is not the reduction's modulus")
    return e, v


def _at_residue_inline(f, r, m) -> Prog:
    e, v = _residue_class(f, r, m)
    return Prog((), R.expr(f"{_paren(_number_print(substitute(e, {v: r.atom})))} % {m.py}"))


def _at_residue_subs(f, r, m) -> Prog:
    e, v = _residue_class(f, r, m)
    return Prog((), R.expr(f"({R.src(e)}).subs({v}, {r.py}) % {m.py}"))


def _at_residue_mod(f, r, m) -> Prog:
    e, v = _residue_class(f, r, m)
    return Prog((), R.expr(f"sympy.Mod({R.src(e)}, {m.py}).subs({v}, {r.py})"))


def _at_residue_reference(f, r, m) -> str:
    e, v = _residue_class(f, r, m)
    return str(int(R.value(e).subs(sympy.Symbol(v), int(r.atom.value))) % int(m.atom.value))


def _at_residue_parity(rng: random.Random) -> R.Case:
    m = rng.randint(2, 200)
    b = rng.randint(2, 40)
    f = rng.choice(["n^2+n", "n^2", f"n^2+{b}n", f"n^3+{b}"])
    if rng.random() < 0.4:
        r = rng.randrange(m)
        return R.Case(f"If $n \\equiv {r} \\pmod{{{m}}}$, find ${f} \\pmod{{{m}}}$.", "residue_at_class(m2, n1, n2)")
    if rng.random() < 0.5:
        q = f"Reduce ${f}$ modulo {m} from the negative residue $n\\equiv {_s(-rng.randint(1, m))}$."
    else:
        q = f"Reduce ${f}$ modulo {m} from the boundary class $n\\equiv {rng.randrange(m)}$."
    nums = TR.transcribe(q).numbers
    at = q.index(" modulo ")
    k = next(i for i, n in enumerate(nums) if n.start > at)  # the modulus, then the class residue
    return R.Case(q, f"residue_at_class(m1, {nums[k + 1].ref}, {nums[k].ref})")


@register
def residue_at_class() -> Op:
    return Op(
        name="residue_at_class",
        params=(("f", T("Any")), ("r", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("the representative written in", _at_residue_inline),
                         Emitter(".subs(n, r) % m", _at_residue_subs), Emitter("sympy.Mod(f, m).subs(n, r)", _at_residue_mod)),
        comparator="int",
        why="f(n) mod m on the class n ≡ r (`reduce` f `modulo` m `from the` class, `if n ≡ r, find`): f(r) mod m, "
            "since f(n) mod m depends only on n mod m",
        words=("reduce", "modulo", "from the", "find"),
        parity=_at_residue_parity,
        reference=_at_residue_reference,
        module="numtheory",
    )


def _square_class_inline(r, m) -> Prog:
    """The square of the representative as written, reduced: what `residue_at_class` writes for n^2."""
    _modulus(m)
    return Prog((), R.expr(f"({r.py}) ** 2 % {m.py}"), consumed=("2",))


def _square_class_pow(r, m) -> Prog:
    _modulus(m)
    return Prog((), f"pow({r.py}, 2, {m.py})", consumed=("2",))


def _square_class_normalized(r, m) -> Prog:
    """The question's own order: normalize the class to its residue in [0, m), then square and reduce."""
    _modulus(m)
    return Prog((), R.expr(f"({r.py} % {m.py}) ** 2 % {m.py}"), consumed=("2",))


def _square_class_reference(r, m) -> str:
    """By another route (N-54): the residue of r, squared, from the table of squares mod m."""
    mv = int(m.atom.value)
    return str([x * x % mv for x in range(mv)][int(r.atom.value) % mv])


def _square_class_parity(rng: random.Random) -> R.Case:
    """The 8.1 `negative_residue` prose template, inside its real range (N-55: class -1..-(m-1), modulus 4..13).
    The parity test caps its diversity bar by this question space (`test_parity.diversity_bar`)."""
    m = rng.randint(4, 13)
    r = -rng.randint(1, m - 1)
    return R.Case(f"Normalize the negative class {_s(r)} mod {m}, then square it.", "square_of_class(n1, n2)")


@register
def square_of_class() -> Op:
    return Op(
        name="square_of_class",
        params=(("r", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("r ** 2 % m", _square_class_inline), Emitter("pow(r, 2, m)", _square_class_pow),
                         Emitter("(r % m) ** 2 % m", _square_class_normalized)),
        comparator="int",
        why="the residue of n^2 on the class n ≡ r (mod m) when the question writes no polynomial (8.1 `normalize the "
            "negative class` r mod m, `then square it`): r^2 mod m, by the power, by pow with a modulus, or in the "
            "question's order, the class normalized first",
        words=("normalize the negative class", "then square it"),
        parity=_square_class_parity,
        reference=_square_class_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- powers, orders, inverses


def _powmod_pow(a, k, m) -> Prog:
    _modulus(m)
    return Prog((), f"pow({a.py}, {k.py}, {m.py})")


def _powmod_plain(a, k, m) -> Prog:
    _modulus(m)
    if _int(k) > 10 ** 5:
        raise NotApplicable("the power is too large to build before reducing")
    return Prog((), R.expr(f"{a.py} ** {k.py} % {m.py}"))


def _powmod_mod(a, k, m) -> Prog:
    _modulus(m)
    return Prog((), R.expr(f"sympy.Mod({a.py} ** {k.py}, {m.py})"))


def _powmod_parity(rng: random.Random) -> R.Case:
    a, k, m = rng.randint(2, 999), rng.randint(1, 5000), rng.randint(2, 999)
    t = rng.randrange(3)
    if t == 0:
        return R.Case(f"Use Euler reduction to compute ${a}^{{{k}}} \\pmod{{{m}}}$.", "powmod(n1, n2, n3)")
    if t == 1:
        return R.Case(f"Find ${a}^{{{k}}} \\bmod {m}$ using Euler's theorem.", "powmod(n1, n2, n3)")
    return R.Case(f"Find the Fermat reduction of ${a}^{{{k}}}$ mod {m}.", "powmod(n1, n2, n3)")


@register
def powmod() -> Op:
    return Op(
        name="powmod",
        params=(("a", T("Int")), ("k", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("pow(a, k, m)", _powmod_pow), Emitter("a ** k % m", _powmod_plain),
                         Emitter("sympy.Mod(a ** k, m)", _powmod_mod)),
        comparator="int",
        why="a^k reduced `mod` m (the question may name `Euler` or `Fermat`; the program computes the value, not "
            "the method)",
        words=("mod", "Euler", "Fermat"),
        parity=_powmod_parity,
        reference=lambda a, k, m: str(pow(int(a.atom.value), int(k.atom.value), int(m.atom.value))),
        module="numtheory",
    )


def _coprime(a, m) -> None:
    if math.gcd(_int(a), _modulus(m)) != 1:
        raise NotApplicable("a and m share a factor: no order or inverse exists")


def _order_n_order(a, m) -> Prog:
    _coprime(a, m)
    return Prog((), f"sympy.n_order({a.py}, {m.py})", consumed=("1",))


def _order_count(a, m) -> Prog:
    _coprime(a, m)
    return Prog((), R.expr(f"next(k for k in itertools.count(1) if pow({a.py}, k, {m.py}) == 1)"))


def _order_min(a, m) -> Prog:
    _coprime(a, m)
    if _int(m) < 2:
        raise NotApplicable("every k works mod 1")
    return Prog((), R.expr(f"min(k for k in range(1, {m.py}) if pow({a.py}, k, {m.py}) == 1)"))


def _order_parity(rng: random.Random) -> R.Case:
    while True:
        a, m = rng.randint(2, 500), rng.randint(3, 3000)
        if math.gcd(a, m) == 1:
            break
    return R.Case(f"What is the least positive $k$ with ${a}^k \\equiv 1 \\pmod{{{m}}}$?", "order(n1, n3)")


@register
def order() -> Op:
    return Op(
        name="order",
        params=(("a", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("sympy.n_order(a, m)", _order_n_order), Emitter("least k by itertools.count", _order_count),
                         Emitter("min over k below m", _order_min)),
        comparator="int",
        why="the multiplicative order of a mod m, the `least positive` k with a^k ≡ 1: the library's n_order, or the "
            "least k by search (the order is below m)",
        words=("least positive",),
        parity=_order_parity,
        reference=lambda a, m: str(sympy.n_order(int(a.atom.value), int(m.atom.value))),
        module="numtheory",
    )


def _positive(n) -> int:
    v = _int(n)
    if v < 1:
        raise NotApplicable(f"{v} is not a positive integer")
    return v


def _totient_lib(n) -> Prog:
    _positive(n)
    return Prog((), f"sympy.totient({n.py})")


def _totient_count(n) -> Prog:
    if _positive(n) > 10 ** 6:
        raise NotApplicable("too many residues to count")
    return Prog((), R.expr(f"sum(1 for k in range(1, {n.py} + 1) if math.gcd(k, {n.py}) == 1)"))


def _totient_product(n) -> Prog:
    _positive(n)
    return Prog((), R.expr(f"{n.py} * math.prod(1 - sympy.Rational(1, p) for p in sympy.primefactors({n.py}))"))


def _totient_parity(rng: random.Random) -> R.Case:
    n = rng.randint(1, 20000)
    return R.Case(rng.choice([f"Use the multiplicative formula to compute $\\varphi({n})$.", f"Find Euler's totient of {n}."]),
                  "totient(n1)")


@register
def totient() -> Op:
    return Op(
        name="totient",
        params=(("n", T("Int")),),
        result_type=T("Int"),
        python_emitters=(Emitter("sympy.totient(n)", _totient_lib), Emitter("count k <= n coprime to n", _totient_count),
                         Emitter("n times (1 - 1/p) over the primes of n", _totient_product)),
        comparator="int",
        why="Euler's `totient` φ(n): the library's totient, the count of k ≤ n coprime to n, or the `multiplicative "
            "formula` n ∏(1 − 1/p)",
        words=("totient", "multiplicative formula"),
        parity=_totient_parity,
        reference=lambda n: str(sympy.totient(int(n.atom.value))),
        module="numtheory",
    )


def _inverse_lib(a, m) -> Prog:
    _coprime(a, m)
    return Prog((), f"sympy.mod_inverse({a.py}, {m.py})", consumed=("1",))


def _inverse_pow(a, m) -> Prog:
    _coprime(a, m)
    return Prog((), f"pow({a.py}, -1, {m.py})", consumed=("1",))


def _inverse_search(a, m) -> Prog:
    _coprime(a, m)
    return Prog((), R.expr(f"next(x for x in range({m.py}) if {a.py} * x % {m.py} == 1)"))


def _inverse_parity(rng: random.Random) -> R.Case:
    while True:
        a, m = rng.randint(1, 3000), rng.randint(2, 3000)
        if math.gcd(a, m) == 1:
            break
    if rng.random() < 0.3:
        return R.Case(f"Solve ${a}u \\equiv 1 \\pmod{{{m}}}$.", "mod_inverse(n1, n3)")
    return R.Case(rng.choice([f"Find the inverse of {a} modulo {m}.", f"Use the gcd gate to invert {a} modulo {m}."]),
                  "mod_inverse(n1, n2)")


@register
def mod_inverse() -> Op:
    return Op(
        name="mod_inverse",
        params=(("a", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("sympy.mod_inverse(a, m)", _inverse_lib), Emitter("pow(a, -1, m)", _inverse_pow),
                         Emitter("least x with a x ≡ 1", _inverse_search)),
        comparator="int",
        why="the `inverse` of a modulo m (`invert`): the library's mod_inverse, three-argument pow with exponent -1, "
            "or the least x with a x ≡ 1",
        words=("inverse", "invert"),
        parity=_inverse_parity,
        reference=lambda a, m: str(sympy.mod_inverse(int(a.atom.value), int(m.atom.value))),
        module="numtheory",
    )


def _wilson(lib: str):
    def build(p, m) -> Prog:
        _positive(p), _modulus(m)
        if _int(p) > 10 ** 5:
            raise NotApplicable("the factorial is too large to build before reducing")
        return Prog((), R.expr(f"{lib}({p.py} - 1) % {m.py}"))
    return build


def _wilson_prod(p, m) -> Prog:
    _positive(p), _modulus(m)
    if _int(p) > 10 ** 5:
        raise NotApplicable("the factorial is too large to build before reducing")
    return Prog((), R.expr(f"math.prod(range(1, {p.py})) % {m.py}"))


def _wilson_parity(rng: random.Random) -> R.Case:
    p = int(sympy.prime(rng.randint(1, 400)))
    if rng.random() < 0.5:
        return R.Case(f"Find the residue of $({p}-1)!$ modulo prime {p}.", "factorial_mod(n1, n3)")
    return R.Case(f"Evaluate the Wilson factorial for prime {p}.", "factorial_mod(n1, n1)")


@register
def factorial_mod() -> Op:
    return Op(
        name="factorial_mod",
        params=(("p", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("math.factorial(p - 1) % m", _wilson("math.factorial")),
                         Emitter("sympy.factorial(p - 1) % m", _wilson("sympy.factorial")),
                         Emitter("prod(range(1, p)) % m", _wilson_prod)),
        comparator="int",
        why="the `residue` of (p − 1)! `modulo` m (the `Wilson factorial`; Wilson's theorem is the method, the program "
            "computes the value)",
        words=("residue", "modulo", "Wilson factorial"),
        parity=_wilson_parity,
        reference=lambda p, m: str(math.factorial(int(p.atom.value) - 1) % int(m.atom.value)),
        module="numtheory",
    )


# ---------------------------------------------------------------- linear Diophantine


def _normalize(lib: str):
    def build(a, b, c) -> Prog:
        if _int(a) == 0 and _int(b) == 0:
            raise NotApplicable("no equation")
        if _int(c) == 0:  # gcd(a, b, 0) and 0 // g are no-op steps (N-45): the homogeneous form is its own op
            raise NotApplicable("the right side is 0: normalize_homogeneous")
        g = R.fresh((), "g")[0]
        return Prog((f"{g} = {lib}({a.py}, {b.py}, {c.py})",), R.expr(f"({a.py} // {g}, {b.py} // {g}, {c.py} // {g})"))
    return build


def _normalize_reference(a, b, c) -> str:
    av, bv, cv = (int(x.atom.value) for x in (a, b, c))
    g = math.gcd(av, bv, cv)
    return str((av // g, bv // g, cv // g))


def _normalize_parity(rng: random.Random) -> R.Case:
    g = rng.randint(1, 120)
    a, b, c = rng.randint(1, 40), rng.randint(1, 40), rng.randint(1, 40)
    if rng.random() < 0.5:
        return R.Case(f"Normalize ${_c(a * g)}x+{_c(b * g)}y={_c(c * g)}$ by the coefficient gcd.", "normalize_by_gcd(n1, n2, n3)")
    return R.Case(f"Apply gcd normalization to ${_c(a * g)}x+{_c(b * g)}y={_c(c * g)}$.", "normalize_by_gcd(n1, n2, n3)")


@register
def normalize_by_gcd() -> Op:
    return Op(
        name="normalize_by_gcd",
        params=(("a", T("Int")), ("b", T("Int")), ("c", T("Int"))),
        result_type=T("Tuple[Int, Int, Int]"),
        python_emitters=(Emitter("math.gcd(a, b, c)", _normalize("math.gcd")), Emitter("sympy.igcd(a, b, c)", _normalize("sympy.igcd"))),
        comparator="expr",
        why="`normalize` a x + b y = c, c ≠ 0, by gcd(a, b, c) (`gcd normalization`): the coefficients (a', b', c') "
            "of the normalized equation (c = 0 is `normalize_homogeneous`)",
        words=("normalize", "gcd normalization"),
        parity=_normalize_parity,
        reference=_normalize_reference,
        module="numtheory",
    )


def _homogeneous(lib: str):
    def build(a, b) -> Prog:
        if _int(a) == 0 and _int(b) == 0:
            raise NotApplicable("no equation")
        g = R.fresh((), "g")[0]
        return Prog((f"{g} = {lib}({a.py}, {b.py})",), R.expr(f"({a.py} // {g}, {b.py} // {g})"), consumed=("0",))
    return build


def _homogeneous_fraction(a, b) -> Prog:
    """a : b in lowest terms is (a', b'), for positive coefficients (Fraction moves a sign onto the numerator)."""
    if _int(a) <= 0 or _int(b) <= 0:
        raise NotApplicable("Fraction normalizes the sign: positive coefficients only")
    f = R.fresh(("x", "y"), "f")[0]
    return Prog((f"{f} = Fraction({a.py}, {b.py})",), R.expr(f"({f}.numerator, {f}.denominator)"), consumed=("0",))


def _homogeneous_reference(a, b) -> str:
    av, bv = int(a.atom.value), int(b.atom.value)
    g = math.gcd(av, bv)
    return str((av // g, bv // g))


def _homogeneous_parity(rng: random.Random) -> R.Case:
    """The three 16.6 `zero_rhs_normalize` templates inside their range (N-55): positive coefficients up to ~1,300."""
    g = rng.randint(1, 120)
    a, b = rng.randint(1, 40), rng.randint(1, 40)
    k = rng.randrange(3)
    if k == 0:
        q = f"Normalize the homogeneous equation ${_c(a * g)}x+{_c(b * g)}y=0$."
    elif k == 1:
        q = f"Find the primitive homogeneous form of ${_c(a * g)}x+{_c(b * g)}y=0$."
    else:
        q = f"Check the zero-rhs gcd gate for ${_c(a * g)}x+{_c(b * g)}y=0$."
    return R.Case(q, "normalize_homogeneous(n1, n2)")


@register
def normalize_homogeneous() -> Op:
    return Op(
        name="normalize_homogeneous",
        params=(("a", T("Int")), ("b", T("Int"))),
        result_type=T("Tuple[Int, Int]"),
        python_emitters=(Emitter("math.gcd(a, b)", _homogeneous("math.gcd")), Emitter("sympy.igcd(a, b)", _homogeneous("sympy.igcd")),
                         Emitter("Fraction(a, b) in lowest terms", _homogeneous_fraction)),
        comparator="expr",
        why="divide a x + b y = 0 by gcd(a, b) (`normalize the homogeneous equation`, its `primitive homogeneous "
            "form`, the `zero-rhs gcd gate`): the coefficients (a', b'); the right side stays 0, so the program "
            "never divides it (N-45)",
        words=("normalize the homogeneous equation", "primitive homogeneous form", "zero-rhs gcd gate"),
        parity=_homogeneous_parity,
        reference=_homogeneous_reference,
        module="numtheory",
    )


def _linear_eq(eq) -> tuple:
    """(difference source, x, y) of a linear equation a x + b y = c the question writes."""
    lhs, rhs = eq.atom.parts
    names = R.letters(eq.node)
    if len(names) != 2:
        raise NotApplicable(f"the equation names {names}, not two unknowns")
    x, y = (sympy.Symbol(n) for n in names)
    poly = R.value(eq.node.args[0]) - R.value(eq.node.args[1])
    if sympy.Poly(poly, x, y).total_degree() != 1:
        raise NotApplicable("the equation is not linear")
    diff = lhs.python() if R.is_zero(rhs.node) else R.sub(lhs.python(), rhs.python())
    return diff, names


def _family_diophantine(eq) -> Prog:
    diff, _ = _linear_eq(eq)
    return Prog((), f"sympy.diophantine({diff})", consumed=("0",) if eq.rhs_is_zero else ())


def _family_reference(eq) -> str:
    diff = R.value(eq.node.args[0]) - R.value(eq.node.args[1])
    return str(sympy.FiniteSet(*sympy.diophantine(diff)))


def _family_parity(rng: random.Random) -> R.Case:
    a, b = rng.randint(1, 200), rng.randint(1, 200)
    c = 0 if rng.random() < 0.2 else rng.randint(1, 500)
    x, y = rng.choice([("x", "y"), ("a", "b"), ("m", "n")])
    return R.Case(rng.choice([f"Solve in integers: ${a}{x}+{b}{y}={c}$.", f"Find all integer pairs with ${a}{x}+{b}{y}={c}$."]),
                  "bezout_family(m1)")


@register
def bezout_family() -> Op:
    return Op(
        name="bezout_family",
        params=(("eq", T("Eq")),),
        result_type=T("Set[Tuple[Expr, Expr]]"),
        python_emitters=(Emitter("sympy.diophantine", _family_diophantine),),
        comparator="family",
        why="every solution of a x + b y = c `in integers` (`find all integer pairs`), as the library's parametric "
            "family in t_0, or the empty set; the `family` comparator reads the DSL's `x = a + bt, y = c - dt` as the "
            "same set of integer points (S3-CG). One shape: a hand family (gcdex, a declared parameter letter) prints "
            "another member point and another parameter name, so no second emitter prints diophantine's text",
        words=("in integers", "find all integer pairs"),
        parity=_family_parity,
        reference=_family_reference,
        module="numtheory",
    )


def _particular_gcdex(a, b, c) -> Prog:
    av, bv, cv = _int(a), _int(b), _int(c)
    if (av, bv) == (0, 0) or cv % math.gcd(av, bv):
        raise NotApplicable("gcd(a, b) does not divide c: no particular solution")
    s, t, g = R.fresh((), "s", "t", "g")
    return Prog((f"{s}, {t}, {g} = sympy.gcdex({a.py}, {b.py})",), R.expr(f"({s} * {c.py} // {g}, {t} * {c.py} // {g})"))


def _particular_reference(a, b, c) -> str:
    av, bv, cv = (int(x.atom.value) for x in (a, b, c))
    s, t, g = sympy.gcdex(av, bv)
    return str((s * cv // g, t * cv // g))


def _particular_parity(rng: random.Random) -> R.Case:
    a, b = rng.randint(1, 60) * rng.randint(1, 40), rng.randint(1, 60) * rng.randint(1, 40)
    c = math.gcd(a, b) * rng.randint(1, 30)
    return R.Case(rng.choice([f"Use Bezout coefficients to produce a particular solution of ${a}x+{b}y={c}$.",
                              f"Find one integer solution to ${a}x+{b}y={c}$."]), "bezout_particular(n1, n2, n3)")


@register
def bezout_particular() -> Op:
    return Op(
        name="bezout_particular",
        params=(("a", T("Int")), ("b", T("Int")), ("c", T("Int"))),
        result_type=T("Tuple[Int, Int]"),
        python_emitters=(Emitter("sympy.gcdex scaled by c / g", _particular_gcdex),),
        comparator="expr",
        why="the `particular solution` (`one integer solution`) the `Bezout coefficients` give: s a + t b = g, "
            "scaled by c / g. One shape: another solution is another answer",
        words=("particular solution", "one integer solution", "Bezout coefficients"),
        parity=_particular_parity,
        reference=_particular_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- Pell, factor pairs, exponential


@functools.cache
def _pell_fundamental(dv: int) -> tuple:
    """(x, y), the least solution of x^2 − D y^2 = 1 (the compiler's feasibility check, never a program line)."""
    return min(diop_DN(dv, 1))


def _pell_check(d) -> tuple:
    dv = _positive(d)
    if math.isqrt(dv) ** 2 == dv:
        raise NotApplicable("a square D has no Pell solution")
    return _pell_fundamental(dv)


def _pell_x(d) -> Prog:
    """x-major search: about x^2 / 2 candidates, so not applicable past x = 3000 (the sandbox's 10 s)."""
    if _pell_check(d)[0] > 3000:
        raise NotApplicable("the fundamental solution is too large for a search over x and y")
    return Prog((), R.expr(f"next((x, y) for x in itertools.count(2) for y in range(1, x) if x ** 2 - {d.py} * y ** 2 == 1)"))


def _pell_y(d) -> Prog:
    """y-major search: y candidates, so not applicable past y = 10^6."""
    if _pell_check(d)[1] > 10 ** 6:
        raise NotApplicable("the fundamental solution is too large for a search over y")
    y = R.fresh((), "y")[0]
    root = f"math.isqrt({d.py} * k ** 2 + 1)"
    return Prog((f"{y} = next(k for k in itertools.count(1) if {root} ** 2 == {d.py} * k ** 2 + 1)",),
                R.expr(f"(math.isqrt({d.py} * {y} ** 2 + 1), {y})"))


def _pell_reference(d) -> str:
    return str(_pell_fundamental(int(d.atom.value)))


_PELL_D = tuple(n for n in range(2, 6001) if math.isqrt(n) ** 2 != n)


def _pell_parity(rng: random.Random) -> R.Case:
    while True:  # a D some emitter can search (y <= 10^6: 2,660 of the nonsquares below 6,001)
        d = rng.choice(_PELL_D)
        if _pell_fundamental(d)[1] <= 10 ** 6:
            break
    return R.Case(f"Use bounded search to solve the first Pell solution for $D={d}$.", "pell_first(n1)")


@register
def pell_first() -> Op:
    return Op(
        name="pell_first",
        params=(("D", T("Int")),),
        result_type=T("Tuple[Int, Int]"),
        python_emitters=(Emitter("least x, then y < x", _pell_x), Emitter("least y with D y^2 + 1 a square", _pell_y)),
        comparator="expr",
        why="the `first Pell solution` (x, y) of x^2 − D y^2 = 1 by `bounded search`. The library's diop_DN has no "
            "dotted path under `import sympy` (C-3)",
        words=("first Pell solution", "bounded search"),
        parity=_pell_parity,
        reference=_pell_reference,
        module="numtheory",
    )


def _pairs_divisors(n) -> Prog:
    _positive(n)
    return Prog((), R.expr(f"{{(d, {n.py} // d) for d in sympy.divisors({n.py}) if d * d <= {n.py}}}"))


def _pairs_isqrt(n) -> Prog:
    _positive(n)
    return Prog((), R.expr(f"{{(d, {n.py} // d) for d in range(1, math.isqrt({n.py}) + 1) if {n.py} % d == 0}}"))


def _pairs_combinations(n) -> Prog:
    _positive(n)
    return Prog((), R.expr(f"{{p for p in itertools.combinations_with_replacement(sympy.divisors({n.py}), 2) "
                           f"if math.prod(p) == {n.py}}}"))


def _pairs_parity(rng: random.Random) -> R.Case:
    n = rng.randint(1, 5000)
    if rng.random() < 0.5:
        return R.Case(f"List all positive integer pairs $(x,y)$ with $x \\le y$ and $xy={_c(n)}$.", "factor_pairs(n1)")
    return R.Case(f"Use a bound on the smaller factor to solve $xy={_c(n)}$ in positive integers with $x \\le y$.",
                  "factor_pairs(n1)")


@register
def factor_pairs() -> Op:
    return Op(
        name="factor_pairs",
        params=(("n", T("Int")),),
        result_type=T("Set[Tuple[Int, Int]]"),
        python_emitters=(Emitter("divisors d with d^2 <= n", _pairs_divisors), Emitter("divisors up to isqrt(n)", _pairs_isqrt),
                         Emitter("pairs of divisors with product n", _pairs_combinations)),
        comparator="set",
        why="all `positive integer pairs` (x, y) with x ≤ y and x y = n (a `bound on the smaller factor`: x ≤ √n)",
        words=("positive integer pairs", "bound on the smaller factor"),
        parity=_pairs_parity,
        reference=lambda n: str(sympy.FiniteSet(*{(d, int(n.atom.value) // d) for d in sympy.divisors(int(n.atom.value))
                                                  if d * d <= int(n.atom.value)})),
        module="numtheory",
    )


def _exp_bounds(a, b, c) -> tuple:
    av, bv, cv = _int(a), _int(b), _int(c)
    if av < 2 or bv < 2 or cv < 1:
        raise NotApplicable("the bases are not at least 2")
    return (f"range(sympy.integer_log({c.py}, {a.py})[0] + 1)", f"range(sympy.integer_log({c.py}, {b.py})[0] + 1)")


def _exp_nested(a, b, c) -> Prog:
    rx, ry = _exp_bounds(a, b, c)
    return Prog((), R.expr(f"{{(x, y) for x in {rx} for y in {ry} if {a.py} ** x + {b.py} ** y == {c.py}}}"))


def _exp_product(a, b, c) -> Prog:
    rx, ry = _exp_bounds(a, b, c)
    return Prog((), R.expr(f"{{(x, y) for x, y in itertools.product({rx}, {ry}) if {a.py} ** x + {b.py} ** y == {c.py}}}"))


def _exp_reference(a, b, c) -> str:
    av, bv, cv = (int(x.atom.value) for x in (a, b, c))
    return str(sympy.FiniteSet(*{(x, y) for x in range(cv.bit_length()) for y in range(cv.bit_length())
                                 if av ** x + bv ** y == cv}))


def _exp_parity(rng: random.Random) -> R.Case:
    a, b = rng.sample([2, 3, 5, 7], 2)
    c = a ** rng.randint(0, 12) + b ** rng.randint(0, 8) + (0 if rng.random() < 0.7 else rng.randint(1, 5))
    return R.Case(f"Use exponent bounds to solve ${a}^x+{b}^y={_c(c)}$.", "exp_diophantine(n1, n2, n3)")


@register
def exp_diophantine() -> Op:
    return Op(
        name="exp_diophantine",
        params=(("a", T("Int")), ("b", T("Int")), ("c", T("Int"))),
        result_type=T("Set[Tuple[Int, Int]]"),
        python_emitters=(Emitter("nested search, exponents to integer_log(c)", _exp_nested),
                         Emitter("itertools.product search", _exp_product)),
        comparator="set",
        why="every (x, y) with a^x + b^y = c in naturals, with `exponent bounds` a^x ≤ c read from c by the "
            "library's integer_log (bases ≥ 2). `c.bit_length()` is not kept by the API manifest",
        words=("exponent bounds",),
        parity=_exp_parity,
        reference=_exp_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- Euclid's formula


def _euclid_params(m, n) -> None:
    mv, nv = _int(m), _int(n)
    if not mv > nv > 0:
        raise NotApplicable("Euclid's parameters are m > n > 0")


def _euclid_triple(m, n) -> Prog:
    _euclid_params(m, n)
    return Prog((), R.expr(f"sorted([{m.py} ** 2 - {n.py} ** 2, 2 * {m.py} * {n.py}, {m.py} ** 2 + {n.py} ** 2])"))


def _euclid_triple_reference(m, n) -> str:
    mv, nv = int(m.atom.value), int(n.atom.value)
    return str(sorted([mv * mv - nv * nv, 2 * mv * nv, mv * mv + nv * nv]))


def _euclid_pair(rng: random.Random) -> tuple:
    m = rng.randint(2, 400)
    return m, rng.randint(1, m - 1)


def _euclid_triple_parity(rng: random.Random) -> R.Case:
    m, n = _euclid_pair(rng)
    if rng.random() < 0.5:
        return R.Case(f"Generate a primitive Pythagorean triple from $m={m}, n={n}$.", "euclid_triple(n1, n2)")
    return R.Case(f"Apply Euclid's formula when the parameters are $m={m}, n={n}$.", "euclid_triple(n1, n2)")


@register
def euclid_triple() -> Op:
    return Op(
        name="euclid_triple",
        params=(("m", T("Int")), ("n", T("Int"))),
        result_type=T("List[Int]"),
        python_emitters=(Emitter("Euclid's formula, sorted", _euclid_triple),),
        comparator="expr",
        why="the Pythagorean triple (m^2 − n^2, 2mn, m^2 + n^2) of `Euclid's formula`, ascending (`generate a "
            "primitive Pythagorean triple`). One shape: the library has no triple generator",
        words=("Euclid's formula", "generate a primitive Pythagorean triple"),
        parity=_euclid_triple_parity,
        reference=_euclid_triple_reference,
        module="numtheory",
    )


def _gap_triple(d, n) -> Prog:
    dv, nv = _int(d), _int(n)
    if dv < 1 or nv < 1:
        raise NotApplicable("Euclid's parameters are m > n > 0")
    m = R.fresh((), "m")[0]
    return Prog((f"{m} = {n.py} + {d.py}",),
                R.expr(f"sorted([{m} ** 2 - {n.py} ** 2, 2 * {m} * {n.py}, {m} ** 2 + {n.py} ** 2])"))


def _gap_triple_reference(d, n) -> str:
    nv = int(n.atom.value)
    mv = nv + int(d.atom.value)
    return str(sorted([mv * mv - nv * nv, 2 * mv * nv, mv * mv + nv * nv]))


def _gap_triple_parity(rng: random.Random) -> R.Case:
    return R.Case(f"Generate the primitive triple for the boundary case $m-n={rng.randint(1, 30)}$ with $n={rng.randint(1, 400)}$.",
                  "euclid_triple_gap(n1, n2)")


@register
def euclid_triple_gap() -> Op:
    return Op(
        name="euclid_triple_gap",
        params=(("d", T("Int")), ("n", T("Int"))),
        result_type=T("List[Int]"),
        python_emitters=(Emitter("m = n + d, then Euclid's formula, sorted", _gap_triple),),
        comparator="expr",
        why="the `primitive triple` of Euclid's formula when the question gives the `boundary case` m − n = d and n: "
            "m = n + d, then (m^2 − n^2, 2mn, m^2 + n^2) ascending. One shape, as euclid_triple",
        words=("primitive triple", "boundary case"),
        parity=_gap_triple_parity,
        reference=_gap_triple_reference,
        module="numtheory",
    )


def _primitive_triple(lib: str):
    def build(a, b, c) -> Prog:
        for x in (a, b, c):
            _positive(x)
        cond = f"{a.py} ** 2 + {b.py} ** 2 == {c.py} ** 2 and {lib}({a.py}, {b.py}, {c.py}) == 1"
        return Prog((), _verdict(cond, PRIMITIVE))
    return build


def _primitive_triple_reference(a, b, c) -> str:
    av, bv, cv = (int(x.atom.value) for x in (a, b, c))
    return PRIMITIVE[0] if av * av + bv * bv == cv * cv and math.gcd(av, bv, cv) == 1 else PRIMITIVE[1]


def _primitive_triple_parity(rng: random.Random) -> R.Case:
    m, n = _euclid_pair(rng)
    k = rng.choice([1, 1, 2, 3])
    t = sorted([m * m - n * n, 2 * m * n, m * m + n * n])
    a, b, c = (k * x for x in t)
    if rng.random() < 0.2:
        c += 1
    return R.Case(f"Decide whether $({a}, {b}, {c})$ is a primitive Pythagorean triple.", "is_primitive_triple(n1, n2, n3)")


@register
def is_primitive_triple() -> Op:
    return Op(
        name="is_primitive_triple",
        params=(("a", T("Int")), ("b", T("Int")), ("c", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("math.gcd", _primitive_triple("math.gcd")), Emitter("sympy.igcd", _primitive_triple("sympy.igcd"))),
        comparator="label",
        why="whether (a, b, c) is a `primitive Pythagorean triple` (`validate primitivity`): a^2 + b^2 = c^2 and "
            "gcd(a, b, c) = 1",
        words=("primitive Pythagorean triple", "validate primitivity"),
        parity=_primitive_triple_parity,
        reference=_primitive_triple_reference,
        module="numtheory",
    )


def _params_triple_gcd(m, n) -> Prog:
    _euclid_params(m, n)
    cond = f"math.gcd({m.py} ** 2 - {n.py} ** 2, 2 * {m.py} * {n.py}, {m.py} ** 2 + {n.py} ** 2) == 1"
    return Prog((), _verdict(cond, PRIMITIVE))


def _params_rule(lib: str):
    def build(m, n) -> Prog:
        _euclid_params(m, n)
        return Prog((), _verdict(f"{lib}({m.py}, {n.py}) == 1 and ({m.py} - {n.py}) % 2 == 1", PRIMITIVE))
    return build


def _params_reference(m, n) -> str:
    mv, nv = int(m.atom.value), int(n.atom.value)
    return PRIMITIVE[0] if math.gcd(mv * mv - nv * nv, 2 * mv * nv, mv * mv + nv * nv) == 1 else PRIMITIVE[1]


def _params_parity(rng: random.Random) -> R.Case:
    m, n = _euclid_pair(rng)
    if rng.random() < 0.5:
        return R.Case(f"Do Euclid parameters $m={m}, n={n}$ produce a primitive triple?", "euclid_params_primitive(n1, n2)")
    return R.Case(f"Test the coprimality condition before using $m={m}, n={n}$ for a primitive triple.",
                  "euclid_params_primitive(n1, n2)")


@register
def euclid_params_primitive() -> Op:
    return Op(
        name="euclid_params_primitive",
        params=(("m", T("Int")), ("n", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("gcd of the generated triple", _params_triple_gcd),
                         Emitter("coprime, opposite parity (math.gcd)", _params_rule("math.gcd")),
                         Emitter("coprime, opposite parity (sympy.igcd)", _params_rule("sympy.igcd"))),
        comparator="label",
        why="whether `Euclid parameters` m > n give a `primitive triple`: the gcd of the triple they generate, or "
            "the rule gcd(m, n) = 1 and m − n odd",
        words=("Euclid parameters", "primitive triple"),
        parity=_params_parity,
        reference=_params_reference,
        module="numtheory",
    )


def _recover_legs(a, b, c) -> tuple:
    """(odd leg, even leg) of a primitive triple the question lists in ascending order (either leg may come first)."""
    for x in (a, b, c):
        _positive(x)
    if _int(a) % 2 == _int(b) % 2:
        raise NotApplicable("a primitive triple has one odd and one even leg")
    if _int(a) ** 2 + _int(b) ** 2 != _int(c) ** 2:
        raise NotApplicable("the listed numbers are not a Pythagorean triple: a leg and c do not fix the other leg")
    return (a, b) if _int(a) % 2 else (b, a)


def _recover_search(a, b, c) -> Prog:
    _recover_legs(a, b, c)
    cond = f"{{m ** 2 - n ** 2, 2 * m * n}} == {{{a.py}, {b.py}}} and m ** 2 + n ** 2 == {c.py}"
    return Prog((), R.expr(f"next((m, n) for m in range(1, math.isqrt({c.py}) + 1) for n in range(1, m) if {cond})"))


def _recover_odd(a, b, c) -> Prog:
    odd, even = _recover_legs(a, b, c)
    return Prog((), R.expr(f"(math.isqrt(({c.py} + {odd.py}) // 2), math.isqrt(({c.py} - {odd.py}) // 2))"),
                consumed=(even.atom.merged,))


def _recover_even(a, b, c) -> Prog:
    odd, even = _recover_legs(a, b, c)
    p = _even_leg_isqrt(even, c)
    return Prog(p.lines, p.result, consumed=(odd.atom.merged,))


def _recover_reference(a, b, c) -> str:
    av, bv, cv = (int(x.atom.value) for x in (a, b, c))
    odd = av if av % 2 else bv
    return str((math.isqrt((cv + odd) // 2), math.isqrt((cv - odd) // 2)))


def _recover_parity(rng: random.Random) -> R.Case:
    while True:
        m, n = _euclid_pair(rng)
        if math.gcd(m, n) == 1 and (m - n) % 2:
            break
    legs = sorted([m * m - n * n, 2 * m * n])
    return R.Case(f"Use $c\\pm a$ to find the Euclid parameters for the triple $({legs[0]}, {legs[1]}, {m * m + n * n})$.",
                  "euclid_recover(n1, n2, n3)")


@register
def euclid_recover() -> Op:
    return Op(
        name="euclid_recover",
        params=(("a", T("Int")), ("b", T("Int")), ("c", T("Int"))),
        result_type=T("Tuple[Int, Int]"),
        python_emitters=(Emitter("search m, n below sqrt(c)", _recover_search),
                         Emitter("m^2 = (c + a)/2, n^2 = (c − a)/2 from the odd leg", _recover_odd),
                         Emitter("m ± n = sqrt(c ± b) from the even leg", _recover_even)),
        comparator="expr",
        why="the `Euclid parameters` (m, n) of a primitive triple listed in ascending order (`c ± a`), its legs "
            "m^2 − n^2 and 2mn in either order: search, m^2 = (c + a)/2 and n^2 = (c − a)/2 from the odd leg a, or "
            "(m ± n)^2 = c ± b from the even leg b",
        words=("Euclid parameters", "c ± a"),
        parity=_recover_parity,
        reference=_recover_reference,
        module="numtheory",
        determined=(("a", "a leg of the triple: the other leg and c fix it, a^2 + b^2 = c^2 (`_recover_legs` refuses "
                          "a triple that breaks it)"),
                    ("b", "a leg of the triple: the other leg and c fix it, a^2 + b^2 = c^2 (`_recover_legs` refuses "
                          "a triple that breaks it)")),
    )


def _even_leg_search(b, c) -> Prog:
    _positive(b), _positive(c)
    cond = f"2 * m * n == {b.py} and m ** 2 + n ** 2 == {c.py}"
    return Prog((), R.expr(f"next((m, n) for m in range(1, math.isqrt({c.py}) + 1) for n in range(1, m) if {cond})"))


def _even_leg_isqrt(b, c) -> Prog:
    _positive(b), _positive(c)
    s, d = R.fresh((), "s", "d")
    return Prog((f"{s} = math.isqrt({c.py} + {b.py})", f"{d} = math.isqrt({c.py} - {b.py})"),
                R.expr(f"(({s} + {d}) // 2, ({s} - {d}) // 2)"))


def _even_leg_reference(b, c) -> str:
    bv, cv = int(b.atom.value), int(c.atom.value)
    s, d = math.isqrt(cv + bv), math.isqrt(cv - bv)
    return str(((s + d) // 2, (s - d) // 2))


def _even_leg_parity(rng: random.Random) -> R.Case:
    m, n = _euclid_pair(rng)
    return R.Case(f"Use the even leg {_c(2 * m * n)} and hypotenuse {_c(m * m + n * n)} to recover Euclid parameters.",
                  "euclid_from_even_leg(n1, n2)")


@register
def euclid_from_even_leg() -> Op:
    return Op(
        name="euclid_from_even_leg",
        params=(("b", T("Int")), ("c", T("Int"))),
        result_type=T("Tuple[Int, Int]"),
        python_emitters=(Emitter("search m, n below sqrt(c)", _even_leg_search),
                         Emitter("m + n = sqrt(c + b), m − n = sqrt(c − b)", _even_leg_isqrt)),
        comparator="expr",
        why="the `Euclid parameters` (m, n) from the `even leg` b = 2mn and the `hypotenuse` c = m^2 + n^2: search, or "
            "(m + n)^2 = c + b and (m − n)^2 = c − b",
        words=("Euclid parameters", "even leg", "hypotenuse"),
        parity=_even_leg_parity,
        reference=_even_leg_reference,
        module="numtheory",
    )


def _n_isqrt(a, c) -> Prog:
    _positive(a), _positive(c)
    return Prog((), R.expr(f"math.isqrt(({c.py} - {a.py}) // 2)"))


def _n_sqrt(a, c) -> Prog:
    _positive(a), _positive(c)
    return Prog((), R.expr(f"sympy.sqrt(sympy.Rational({c.py} - {a.py}, 2))"))


def _n_search(a, c) -> Prog:
    _positive(a), _positive(c)
    return Prog((), R.expr(f"next(n for n in itertools.count(1) if 2 * n ** 2 == {c.py} - {a.py})"))


def _n_parity(rng: random.Random) -> R.Case:
    m, n = _euclid_pair(rng)
    a, c = m * m - n * n, m * m + n * n
    if rng.random() < 0.5:
        return R.Case(f"Find Euclid's smaller parameter from odd leg {_c(a)} and hypotenuse {_c(c)}.", "euclid_n_from(n1, n2)")
    return R.Case(f"For a primitive triple with odd leg {_c(a)} and hypotenuse {_c(c)}, recover $n$.", "euclid_n_from(n1, n2)")


@register
def euclid_n_from() -> Op:
    return Op(
        name="euclid_n_from",
        params=(("a", T("Int")), ("c", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("math.isqrt((c - a) // 2)", _n_isqrt), Emitter("sympy.sqrt(Rational(c - a, 2))", _n_sqrt),
                         Emitter("least n with 2 n^2 = c − a", _n_search)),
        comparator="int",
        why="Euclid's `smaller parameter` n from the `odd leg` a = m^2 − n^2 and the `hypotenuse` c = m^2 + n^2: "
            "n^2 = (c − a)/2",
        words=("smaller parameter", "odd leg", "hypotenuse"),
        parity=_n_parity,
        reference=lambda a, c: str(math.isqrt((int(c.atom.value) - int(a.atom.value)) // 2)),
        module="numtheory",
    )


# ---------------------------------------------------------------- sum of two squares


def _two_squares(eq) -> tuple:
    """(c, x, y) of `x^2 + y^2 = c`."""
    lhs, rhs = eq.node.args
    if not (lhs.kind == "add" and all(_is_square_of_letter(t) for t in lhs.args) and rhs.kind == "int"):
        raise NotApplicable("not x^2 + y^2 = c")
    return R.src(rhs), lhs.args[0].args[0].text, lhs.args[1].args[0].text


def _squares_search(eq) -> Prog:
    c, x, _ = _two_squares(eq)
    rest = f"{c} - {x} ** 2"
    return Prog((), _verdict(f"any(math.isqrt({rest}) ** 2 == {rest} for {x} in range(math.isqrt({c}) + 1))", SOLVABLE))


def _squares_factor(eq) -> Prog:
    c, _, _ = _two_squares(eq)
    if int(c) < 1:
        raise NotApplicable("the factor test reads a positive c")
    cond = f"all(sympy.multiplicity(p, {c}) % 2 == 0 for p in sympy.primefactors({c}) if p % 4 == 3)"
    return Prog((), _verdict(cond, SOLVABLE))


def _squares_diophantine(eq) -> Prog:
    c, x, y = _two_squares(eq)
    return Prog((), _verdict(f"sympy.diophantine({x} ** 2 + {y} ** 2 - {c})", SOLVABLE))


def _squares_reference(eq) -> str:
    c = int(_two_squares(eq)[0])
    ok = any(math.isqrt(c - x * x) ** 2 == c - x * x for x in range(math.isqrt(c) + 1))
    return SOLVABLE[0] if ok else SOLVABLE[1]


def _sum_squares_parity(rng: random.Random) -> R.Case:
    c = rng.randint(1, 20000)
    return R.Case(rng.choice([f"Decide whether $x^2+y^2={_c(c)}$ has an integer solution.",
                              f"Reject integer solutions to $x^2+y^2={_c(c)}$ using residues."]), "sum_two_squares(m1)")


@register
def sum_two_squares() -> Op:
    return Op(
        name="sum_two_squares",
        params=(("eq", T("Eq")),),
        result_type=T("Label"),
        python_emitters=(Emitter("search x up to isqrt(c)", _squares_search),
                         Emitter("primes 3 mod 4 to even powers", _squares_factor),
                         Emitter("sympy.diophantine is nonempty", _squares_diophantine)),
        comparator="label",
        why="whether x^2 + y^2 = c `has an integer solution` (`reject integer solutions`): search x, the two-squares "
            "theorem (every prime 3 mod 4 to an even power), or the library's diophantine. sum_of_squares has no "
            "dotted path under `import sympy` (C-3)",
        words=("has an integer solution", "reject integer solutions"),
        parity=_sum_squares_parity,
        reference=_squares_reference,
        module="numtheory",
    )


# ---------------------------------------------------------------- W-B3 (B3 pass 3 and the API-map hosts of bands 16, 23)
#
# The Python halves of dual lanes in bands 16 and 23 (STYLE §6.1, R-C: number theory is taught in Python; T-012:
# the question ends with `Use Python.` or `Use Lean.`). Where the Lean half is an op of `lean_numtheory.py` that
# computes the same object, the Python op keeps its name (`two_square_pairs`, `zero_term_square_x`,
# `power_order_mod_two_power`, `pell_residues`, `phi_tau_sigma_product`, `euler_residue`), as
# `crt_then_power` does. `blocking_prime` and `pell_first_or_none` have other names: the Lean ops of those lanes
# state a set (`two_square_prime_obstruction`) or have a Python namesake that serves another question
# (`pell_first`, 16.8, which never asks for `no solution`).

_EULER_INVALID = "Euler invalid"


def _euler_parts(b, e, m) -> None:
    if _int(b) < 1 or _int(e) < 0 or _modulus(m) < 2:
        raise NotApplicable("Euler's move reads a base b ≥ 1, an exponent e ≥ 0 and a modulus m ≥ 2")


def _euler_pow(b, e, m) -> Prog:
    _euler_parts(b, e, m)
    return Prog((), _gated(f"pow({b.py}, {e.py}, {m.py})", b, m))


def _euler_plain(b, e, m) -> Prog:
    _euler_parts(b, e, m)
    if _int(e) > 10 ** 5:
        raise NotApplicable("the power is too large to build before reducing")
    return Prog((), _gated(f"{b.py} ** {e.py} % {m.py}", b, m))


def _euler_mod(b, e, m) -> Prog:
    _euler_parts(b, e, m)
    return Prog((), _gated(f"sympy.Mod({b.py} ** {e.py}, {m.py})", b, m))


def _gated(residue: str, b, m) -> str:
    """The residue when Euler's gate gcd(b, m) = 1 holds, else the DSL's rejection label (positive outcome first,
    the gate never negated: STYLE §4.4)."""
    return R.expr(f"{residue} if math.gcd({b.py}, {m.py}) == 1 else {_EULER_INVALID!r}")


def _euler_reference(b, e, m) -> str:
    """By Euler's theorem, another route than every emitter (N-54): b^e ≡ b^(e mod φ(m)) (mod m) for b coprime to m."""
    bv, ev, mv = (int(x.atom.value) for x in (b, e, m))
    if math.gcd(bv, mv) != 1:
        return _EULER_INVALID
    return str(pow(bv, ev % int(sympy.totient(mv)), mv))


_EULER_FRAMES = ("Select the legal Euler/Fermat/Wilson move for base={b}, exponent={e}, modulus={m} and compute or reject it.",
                 "Audit the theorem preconditions in base={b}, exponent={e}, modulus={m}, then finish the modular "
                 "calculation or rejection.")


def _euler_parity(rng: random.Random) -> R.Case:
    """The 16.11 euler lanes' pools (N-55): bases 2-24, the five exponents, moduli 8-101, both gate outcomes; the
    admitted frames only (the third frame is excluded, theorem-families.md §8 B-10)."""
    b = rng.choice([2, 3, 4, 6, 7, 10, 11, 24])
    e = rng.choice([10, 24, 99, 100, 101, 999])
    m = rng.choice([8, 9, 10, 12, 18, 24, 25, 27, 49, 100, 101])
    return R.Case(rng.choice(_EULER_FRAMES).format(b=b, e=e, m=m), "euler_residue(n1, n2, n3)")


@register
def euler_residue() -> Op:
    return Op(
        name="euler_residue",
        params=(("b", T("Int")), ("e", T("Int")), ("m", T("Int"))),
        result_type=T("Label"),
        python_emitters=(Emitter("pow(b, e, m) under the gcd gate", _euler_pow),
                         Emitter("b ** e % m under the gcd gate", _euler_plain),
                         Emitter("sympy.Mod(b ** e, m) under the gcd gate", _euler_mod)),
        comparator="int",
        why="the `legal Euler` move for base b, exponent e, modulus m: `compute or reject` it, the residue b^e mod m "
            "when gcd(b, m) = 1 and the label `Euler invalid` otherwise (16.11 `euler_valid`, `euler_invalid`, one "
            "template group); the program checks the gate and computes the value, never the reduction by φ(m)",
        words=("legal Euler", "compute or reject", "Euler invalid"),
        parity=_euler_parity,
        reference=_euler_reference,
        module="numtheory",
    )


# ---- two_square_pairs (16.24), zero_term_square_x / _y (16.25)


def _bounded(n) -> int:
    v = _int(n)
    if not 0 <= v <= 10 ** 7:
        raise NotApplicable(f"N = {v} is outside 0..10^7 (the searches run to √N)")
    return v


def _pairs_cwr(n) -> Prog:
    _bounded(n)
    return Prog((), R.expr(f"{{(x, y) for x, y in itertools.combinations_with_replacement(range(math.isqrt({n.py}) + 1), 2) "
                           f"if x ** 2 + y ** 2 == {n.py}}}"), consumed=("0",))


def _pairs_nested(n) -> Prog:
    _bounded(n)
    return Prog((), R.expr(f"{{(x, y) for y in range(math.isqrt({n.py}) + 1) for x in range(y + 1) "
                           f"if x ** 2 + y ** 2 == {n.py}}}"), consumed=("0",))


def _pairs_root(n) -> Prog:
    """x ≤ y means x² ≤ N/2; for each such x the only y is ⌊√(N − x²)⌋, kept when it squares back."""
    _bounded(n)
    rest = f"{n.py} - x ** 2"
    return Prog((), R.expr(f"{{(x, math.isqrt({rest})) for x in range(math.isqrt({n.py} // 2) + 1) "
                           f"if math.isqrt({rest}) ** 2 == {rest}}}"), consumed=("0",))


def _pairs_reference(n) -> str:
    """sympy's diophantine over every sign, folded to 0 ≤ x ≤ y: another route than the searches (N-54)."""
    nv = int(n.atom.value)
    x, y = sympy.symbols("x y", integer=True)
    sols = sympy.diophantine(x ** 2 + y ** 2 - nv) if nv > 0 else {(0, 0)}
    return str(sympy.FiniteSet(*{tuple(sorted((abs(int(a)), abs(int(b))))) for a, b in sols}))


_PAIR_FRAMES = ("Find all pairs of integers 0 <= x <= y with x^2+y^2={n}, or answer no solution.",
                "Which pairs of integers 0 <= x <= y satisfy x^2+y^2={n}? Answer no solution if none do.",
                "List every pair (x, y) of integers with 0 <= x <= y and x^2+y^2={n}; answer no solution if there is none.")


def _pairs_parity(rng: random.Random) -> R.Case:
    """16.24's range (N-55): N up to 299, about half of them sums of two squares."""
    if rng.random() < 0.5:
        x = rng.randint(0, 12)
        n = x * x + rng.randint(x, 12) ** 2
    else:
        n = rng.randint(1, 299)
    return R.Case(rng.choice(_PAIR_FRAMES).format(n=f"{n:,}"), "two_square_pairs(n4)")


@register
def two_square_pairs() -> Op:
    return Op(
        name="two_square_pairs",
        params=(("N", T("Int")),),
        result_type=T("Label"),
        python_emitters=(Emitter("combinations_with_replacement of 0..⌊√N⌋", _or_no_solution("Tuple[Int, Int]", _pairs_cwr)),
                         Emitter("y up to ⌊√N⌋, x up to y", _or_no_solution("Tuple[Int, Int]", _pairs_nested)),
                         Emitter("x up to ⌊√(N/2)⌋, y = ⌊√(N − x²)⌋", _or_no_solution("Tuple[Int, Int]", _pairs_root))),
        comparator="set",
        why="`all pairs of integers` 0 ≤ x ≤ y with x^2 + y^2 = N (`which pairs`, `list every pair`), or the label "
            "the question names when there is none (`no solution`): the unordered pairs of 0..⌊√N⌋, a search with "
            "x ≤ y, or each x ≤ √(N/2) with its one candidate y",
        words=("all pairs of integers", "which pairs", "list every pair", "no solution"),
        parity=_pairs_parity,
        reference=_set_or_none_reference(_pairs_reference),
        module="numtheory",
    )


def _zero_term(unknown_first: bool):
    """The (x, y) answer of x² + y² = N with one coordinate 0: the other is √N when N is a square."""
    def pair(r: str) -> str:
        return f"({r}, 0)" if unknown_first else f"(0, {r})"

    def isqrt(n) -> Prog:
        _bounded(n)
        return Prog((f"r = math.isqrt({n.py})",), R.expr(f"{pair('r')} if r ** 2 == {n.py} else 'no solution'"))

    def nthroot(n) -> Prog:
        _bounded(n)
        return Prog((f"r, exact = sympy.integer_nthroot({n.py}, 2)",), R.expr(f"{pair('r')} if exact else 'no solution'"))

    return (Emitter("r = isqrt(N), kept when r² = N", isqrt), Emitter("integer_nthroot(N, 2) and its exact flag", nthroot))


def _zero_term_reference(unknown_first: bool):
    def ref(n) -> str:
        s = sympy.sqrt(int(n.atom.value))
        if not s.is_Integer:
            return "no solution"
        return str((int(s), 0) if unknown_first else (0, int(s)))
    return ref


_ZERO_FRAMES = {
    True: ("Is x^2+y^2={n} solvable in natural numbers with y=0? Answer (x, y), or no solution.",
           "Solve x^2+y^2={n} in natural numbers x, y with y=0; give (x, y) or no solution."),
    False: ("In x^2+y^2={n}, set x=0. Which natural number y solves it? Answer (x, y), or no solution.",
            "Find natural numbers x and y with x^2+y^2={n} and x=0. Answer (x, y), or no solution if there are none."),
}


def _zero_term_parity(unknown_first: bool):
    def parity(rng: random.Random) -> R.Case:
        """16.25's range (N-55): N up to 89,903, about half of them squares."""
        n = rng.randint(1, 299) ** 2 if rng.random() < 0.5 else rng.randint(2, 89903)
        op = "zero_term_square_x" if unknown_first else "zero_term_square_y"
        return R.Case(rng.choice(_ZERO_FRAMES[unknown_first]).format(n=f"{n:,}"), f"{op}(n3)")
    return parity


def _zero_term_op(unknown_first: bool) -> Op:
    known, unknown = ("y", "x") if unknown_first else ("x", "y")
    return Op(
        name=f"zero_term_square_{unknown}",
        params=(("N", T("Int")),),
        result_type=T("Label"),
        python_emitters=_zero_term(unknown_first),
        comparator="expr",
        why=f"x^2 + y^2 = N in `natural numbers` with {known} = 0 (`set {known}=0`): {unknown} is the square root of "
            f"N when N is a square, else `no solution`; the answer is the pair `(x, y)`",
        words=("natural numbers", f"set {known}=0", "no solution", "(x, y)"),
        parity=_zero_term_parity(unknown_first),
        reference=_zero_term_reference(unknown_first),
        module="numtheory",
    )


zero_term_square_x = register(lambda: _zero_term_op(True))
zero_term_square_y = register(lambda: _zero_term_op(False))


# ---- blocking_prime (23.10 factor_3mod4_obstruct)


def _blocking_parts(n, r, m) -> int:
    nv = _int(n)
    if (_int(r), _int(m)) != (3, 4) or nv < 2:
        raise NotApplicable("the two-square criterion reads primes ≡ 3 (mod 4) of an N ≥ 2")
    blocking = [p for p, e in sympy.factorint(nv).items() if p % 4 == 3 and e % 2 == 1]
    if len(blocking) != 1:
        raise NotApplicable(f"N = {nv} has {len(blocking)} blocking primes; the question names one")
    return nv


def _blocking_factorint(n, r, m) -> Prog:
    _blocking_parts(n, r, m)
    return Prog((f"f = sympy.factorint({n.py})",), R.expr(f"next(p for p in f if p % {m.py} == {r.py} and f[p] % 2 == 1)"))


def _blocking_multiplicity(n, r, m) -> Prog:
    _blocking_parts(n, r, m)
    return Prog((), R.expr(f"next(p for p in sympy.primefactors({n.py}) if p % {m.py} == {r.py} "
                           f"and sympy.multiplicity(p, {n.py}) % 2 == 1)"))


def _blocking_reference(n, r, m) -> str:
    """Trial division, another route than the library's factorizations (N-54)."""
    nv, out, k = int(n.atom.value), [], 2
    while k * k <= nv:
        e = 0
        while nv % k == 0:
            nv //= k
            e += 1
        if e % 2 and k % 4 == 3:
            out.append(k)
        k += 1
    if nv > 1 and nv % 4 == 3:
        out.append(nv)
    return str(out[0])


def _blocking_parity(rng: random.Random) -> R.Case:
    """23.10's instances (N-55): one prime p ≡ 3 (mod 4) to an odd power, times a square and a sum of two squares."""
    p = rng.choice([3, 7, 11, 19, 23, 31, 43])
    n = p ** rng.choice([1, 3, 5]) * rng.choice([1, 2, 5, 10, 13]) * rng.choice([1, 4, 9, 49])
    t = f"{n:,}"
    k = rng.randrange(3)
    if k == 0:
        return R.Case(f"Show n={t} fails the two-square test and report the blocking 3-mod-4 prime factor.",
                      "blocking_prime(n1, n2, n3)")
    if k == 1:
        return R.Case(f"Report the blocking 3-mod-4 prime factor that obstructs the two-square representation (n={t}).",
                      "blocking_prime(n3, n1, n2)")
    return R.Case(f"Use factor parity to name the 3-mod-4 prime that blocks every x,y with n={t}.", "blocking_prime(n3, n1, n2)")


@register
def blocking_prime() -> Op:
    return Op(
        name="blocking_prime",
        params=(("N", T("Int")), ("r", T("Int")), ("m", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("factorint: the prime ≡ r (mod m) at an odd exponent", _blocking_factorint),
                         Emitter("primefactors and multiplicity", _blocking_multiplicity)),
        comparator="int",
        why="`the blocking` prime of the two-square test (`3-mod-4 prime`, at an odd power) in the factorization "
            "of N, which the question says is one prime: the factorization's exponents, or each prime factor's "
            "multiplicity",
        words=("the blocking", "3-mod-4 prime"),
        parity=_blocking_parity,
        reference=_blocking_reference,
        module="numtheory",
    )


# ---- power_order_mod_two_power (23.14 lte_then_order)


def _order_parts(p, k, b) -> None:
    pv, kv, bv = _int(p), _int(k), _int(b)
    if pv < 2 or kv < 1 or bv < 2 or math.gcd(bv, pv) != 1:
        raise NotApplicable("an order mod p^k reads p ≥ 2, k ≥ 1 and a base b ≥ 2 coprime to p")


def _order_power_n_order(p, k, b) -> Prog:
    _order_parts(p, k, b)
    return Prog((), f"sympy.n_order({b.py}, {p.py} ** {k.py})", consumed=("1",))


def _order_power_divides(p, k, b) -> Prog:
    _order_parts(p, k, b)
    return Prog((), R.expr(f"next(e for e in itertools.count(1) if ({b.py} ** e - 1) % {p.py} ** {k.py} == 0)"))


def _order_power_pow(p, k, b) -> Prog:
    _order_parts(p, k, b)
    return Prog((), R.expr(f"next(e for e in itertools.count(1) if pow({b.py}, e, {p.py} ** {k.py}) == 1)"))


def _order_power_reference(p, k, b) -> str:
    """The least divisor d of the Carmichael exponent λ(p^k) with b^d ≡ 1: another route (N-54)."""
    pv, kv, bv = (int(x.atom.value) for x in (p, k, b))
    mod = pv ** kv
    return str(next(d for d in sympy.divisors(int(sympy.reduced_totient(mod))) if pow(bv, d, mod) == 1))


def _order_power_parity(rng: random.Random) -> R.Case:
    """23.14 `lte_then_order`'s range (N-55): p = 2, k 2-9, odd b up to 99."""
    k, b = rng.randint(2, 9), rng.randrange(3, 100, 2)
    t = rng.randrange(4)
    if t == 0:
        return R.Case(f"Determine the least positive exponent e for which 2^{k} divides {b}^e − 1.",
                      "power_order_mod_two_power(n1, n2, n3)")
    if t == 1:
        return R.Case(f"Find the least positive integer e with 2^{k} ∣ {b}^e − 1.", "power_order_mod_two_power(n1, n2, n3)")
    if t == 2:
        return R.Case(f"For b = {b}, find the least e ≥ 1 with b^e − 1 divisible by 2^{k}.",
                      "power_order_mod_two_power(n4, n5, n1)")
    return R.Case(f"What is the smallest e ≥ 1 such that {b}^e ≡ 1 (mod 2^{k})?", "power_order_mod_two_power(n4, n5, n2)")


@register
def power_order_mod_two_power() -> Op:
    return Op(
        name="power_order_mod_two_power",
        params=(("p", T("Int")), ("k", T("Int")), ("b", T("Int"))),
        result_type=T("Int"),
        python_emitters=(Emitter("sympy.n_order(b, p ** k)", _order_power_n_order),
                         Emitter("least e with p^k | b^e − 1", _order_power_divides),
                         Emitter("least e with pow(b, e, p^k) == 1", _order_power_pow)),
        comparator="int",
        why="the `least positive exponent` e with p^k | b^e − 1 (`smallest e`, b^e ≡ 1 mod p^k): the multiplicative "
            "order of b mod p^k, by the library's n_order or the least e by search",
        words=("least positive exponent", "smallest e"),
        parity=_order_power_parity,
        reference=_order_power_reference,
        module="numtheory",
    )


# ---- Pell by continued fractions: pell_residues (23.14), pell_first_or_none (16.21)


def _pell_d(d) -> int:
    dv = _int(d)
    if not 1 <= dv <= 10 ** 4:
        raise NotApplicable(f"D = {dv} is outside 1..10^4")
    return dv


def _convergent_pair(d) -> str:
    """The first convergent (p, q) of √D with p² − D q² = 1: the fundamental solution (continued fractions)."""
    return (f"((sympy.numer(c), sympy.denom(c)) for c in sympy.continued_fraction_convergents("
            f"sympy.continued_fraction_periodic(0, 1, {d.py})) if sympy.numer(c) ** 2 - {d.py} * sympy.denom(c) ** 2 == 1)")


def _search_y_pair(d) -> str:
    """The least y with D y² + 1 a square, and that square's root: the fundamental solution (x, y)."""
    sq = f"{d.py} * y ** 2 + 1"
    return f"((math.isqrt({sq}), y) for y in itertools.count(1) if math.isqrt({sq}) ** 2 == {sq})"


def _search_x_pair(d) -> str:
    return f"((x, y) for x in itertools.count(2) for y in range(1, x) if x ** 2 - {d.py} * y ** 2 == 1)"


def _nonsquare(d) -> tuple:
    dv = _pell_d(d)
    if math.isqrt(dv) ** 2 == dv:
        raise NotApplicable("a square D has no positive Pell solution")
    return _pell_fundamental(dv)


def _residues_convergents(d, m) -> Prog:
    _nonsquare(d), _modulus(m)
    return Prog((f"x, y = next{_convergent_pair(d)}",), R.expr(f"(x % {m.py}, y % {m.py})"), consumed=("0",))


def _residues_search_y(d, m) -> Prog:
    if _nonsquare(d)[1] > 10 ** 6:
        raise NotApplicable("the fundamental solution is too large for a search over y")
    _modulus(m)
    return Prog((f"x, y = next{_search_y_pair(d)}",), R.expr(f"(x % {m.py}, y % {m.py})"), consumed=("0",))


def _residues_search_x(d, m) -> Prog:
    if _nonsquare(d)[0] > 3000:
        raise NotApplicable("the fundamental solution is too large for a search over x and y")
    _modulus(m)
    return Prog((f"x, y = next{_search_x_pair(d)}",), R.expr(f"(x % {m.py}, y % {m.py})"), consumed=("0",))


def _residues_reference(d, m) -> str:
    x, y = _pell_fundamental(int(d.atom.value))
    mv = int(m.atom.value)
    return str((x % mv, y % mv))


_PELL_RES_FRAMES = ("The smallest positive solution of x^2 − {d}y^2 = 1 is (x, y). Compute (x mod {m}, y mod {m}).",
                    "Find the fundamental solution (x, y) of x^2 − {d}y^2 = 1 with x, y > 0 least, and report "
                    "(x mod {m}, y mod {m}).",
                    "Let (x, y) be the fundamental (least positive) solution of x^2 − {d}y^2 = 1. Give (x mod {m}, y mod {m}).")


def _residues_parity(rng: random.Random) -> R.Case:
    """23.14 `pell_then_residue`'s range (N-55): non-square D up to 60, moduli 3-13."""
    while True:
        d = rng.randint(2, 60)
        if math.isqrt(d) ** 2 != d:
            break
    return R.Case(rng.choice(_PELL_RES_FRAMES).format(d=d, m=rng.randint(3, 13)), "pell_residues(n2, n6)")


@register
def pell_residues() -> Op:
    return Op(
        name="pell_residues",
        params=(("D", T("Int")), ("m", T("Int"))),
        result_type=T("Tuple[Int, Int]"),
        python_emitters=(Emitter("the first convergent of √D that solves it", _residues_convergents),
                         Emitter("least y with D y^2 + 1 a square", _residues_search_y),
                         Emitter("least x, then y < x", _residues_search_x)),
        comparator="tuple",
        why="the `fundamental solution` (x, y) of x^2 − D y^2 = 1 (the `smallest positive solution`), then `(x mod m, "
            "y mod m)`: the first convergent of the continued fraction of √D that solves it, or the least y or x by "
            "search",
        words=("fundamental solution", "smallest positive solution", "(x mod m, y mod m)"),
        parity=_residues_parity,
        reference=_residues_reference,
        module="numtheory",
    )


def _first_convergents(d) -> Prog:
    _pell_d(d)
    return Prog((), R.expr(f"next({_convergent_pair(d)}, 'no solution')"), consumed=("0",))


def _square_gate(d, pair: str) -> str:
    """No positive solution when D is a square, else the first hit (the gate first: the search never ends at a
    square D)."""
    return R.expr(f"'no solution' if math.isqrt({d.py}) ** 2 == {d.py} else next({pair})")


def _first_search_y(d) -> Prog:
    dv = _pell_d(d)
    if math.isqrt(dv) ** 2 != dv and _pell_fundamental(dv)[1] > 10 ** 6:
        raise NotApplicable("the fundamental solution is too large for a search over y")
    return Prog((), _square_gate(d, _search_y_pair(d)), consumed=("0",))


def _first_search_x(d) -> Prog:
    dv = _pell_d(d)
    if math.isqrt(dv) ** 2 != dv and _pell_fundamental(dv)[0] > 3000:
        raise NotApplicable("the fundamental solution is too large for a search over x and y")
    return Prog((), _square_gate(d, _search_x_pair(d)), consumed=("0",))


def _first_reference(d) -> str:
    dv = int(d.atom.value)
    return "no solution" if math.isqrt(dv) ** 2 == dv else str(_pell_fundamental(dv))


_PELL_FIRST_FRAMES = ("Find the fundamental (smallest positive) solution of x^2-{d}y^2=1, or answer no solution.",
                      "Find the smallest positive integers x, y with x^2-{d}y^2=1, or answer no solution if none exist.")


def _first_parity(rng: random.Random) -> R.Case:
    """16.21's range (N-55): D up to 900, squares about a third of the draws, fundamental x at most 3000."""
    while True:
        d = rng.randint(2, 30) ** 2 if rng.random() < 0.35 else rng.randint(2, 900)
        if math.isqrt(d) ** 2 == d or _pell_fundamental(d)[0] <= 3000:
            break
    return R.Case(rng.choice(_PELL_FIRST_FRAMES).format(d=d), "pell_first_or_none(n2)")


@register
def pell_first_or_none() -> Op:
    return Op(
        name="pell_first_or_none",
        params=(("D", T("Int")),),
        result_type=T("Label"),
        python_emitters=(Emitter("the first convergent of √D that solves it, else none", _first_convergents),
                         Emitter("square D gate, then the least y", _first_search_y),
                         Emitter("square D gate, then the least x", _first_search_x)),
        comparator="expr",
        why="the `fundamental` (`smallest positive`) solution (x, y) of x^2 − D y^2 = 1, `or answer no solution` "
            "(a square D has none): the first convergent of √D that solves it (a square D has a finite expansion "
            "and no such convergent), or a search behind the square-D gate",
        words=("fundamental", "smallest positive", "or answer no solution"),
        parity=_first_parity,
        reference=_first_reference,
        module="numtheory",
    )


# ---- phi_tau_sigma_product (16.12 `coprime_product`, `noncoprime_product_gate`)
#
# 16.12 `phi_tau_sigma` stays Lean only: it shares its 6 templates with `n_equals_one` (none), and
# arithmetic-functions.md holds every tool choice of that group until the maintainer rules on M-9 P2.


def _pts_library(n: str) -> str:
    return f"(sympy.totient({n}), sympy.divisor_count({n}), sympy.divisor_sigma({n}))"


def _pts_divisors(n: str) -> tuple:
    return (f"d = sympy.divisors({n})",), f"(sympy.totient({n}), len(d), sum(d))"


def _pts_definition(n: str) -> tuple:
    return (f"d = sympy.divisors({n})",), f"(sum(1 for k in range(1, {n} + 1) if math.gcd(k, {n}) == 1), len(d), sum(d))"


def _pts_product(shape: str):
    """n = a b is used at least twice, so it is bound once (STYLE §4.3, the names rule)."""
    def build(a, b) -> Prog:
        if not 1 <= _int(a) * _int(b) <= 10 ** 6 or min(_int(a), _int(b)) < 1:
            raise NotApplicable("n = a b is outside 1..10^6")
        bind = (f"n = {a.py} * {b.py}",)
        if shape == "library":
            return Prog(bind, R.expr(_pts_library("n")))
        lines, result = (_pts_divisors if shape == "divisors" else _pts_definition)("n")
        return Prog(bind + lines, R.expr(result))
    return build


def _pts_of(nv: int) -> str:
    """φ, τ, σ by the multiplicative formulas over the factorization: another route than every emitter (N-54)."""
    phi = tau = sigma = 1
    for p, e in sympy.factorint(nv).items():
        phi *= p ** (e - 1) * (p - 1)
        tau *= e + 1
        sigma *= (p ** (e + 1) - 1) // (p - 1)
    return str((phi, tau, sigma))


_PTS_PRODUCT_FRAMES = ("Use coprime multiplicativity to compute phi, tau, sigma for {a}*{b}.",
                       "Multiply local arithmetic-function values for the coprime product {a}*{b}.",
                       "Check gcd({a},{b}) before evaluating arithmetic functions of their product.",
                       "Find phi(ab), tau(ab), sigma(ab) for coprime a={a}, b={b}.",
                       "Merge prime exponents for the non-coprime product {a}*{b}.",
                       "Compute arithmetic functions of {a}*{b} after rejecting the coprime shortcut.",
                       "Audit non-coprime multiplicativity for a={a}, b={b}.",
                       "Check the shared prime factor before evaluating phi, tau, sigma of {a}*{b}.")


def _pts_product_parity(rng: random.Random) -> R.Case:
    """16.12 `coprime_product` and `noncoprime_product_gate`'s range (N-55): factors up to 101."""
    a, b = rng.randint(2, 101), rng.randint(2, 101)
    return R.Case(rng.choice(_PTS_PRODUCT_FRAMES).format(a=a, b=b), "phi_tau_sigma_product(n1, n2)")


@register
def phi_tau_sigma_product() -> Op:
    return Op(
        name="phi_tau_sigma_product",
        params=(("a", T("Int")), ("b", T("Int"))),
        result_type=T("Tuple[Int, Int, Int]"),
        python_emitters=(Emitter("n = a b; totient, divisor_count, divisor_sigma", _pts_product("library")),
                         Emitter("n = a b; totient and the divisor list", _pts_product("divisors")),
                         Emitter("n = a b; each by its definition", _pts_product("definition"))),
        comparator="tuple",
        why="`phi, tau, sigma` of the product n = a b, `coprime product` or not (φ the count of units, τ the number "
            "of divisors, σ their sum; the question may name the `multiplicative` formulas, the program computes the "
            "values of n and never splits it): the library's totient, divisor_count and divisor_sigma; the totient "
            "and the divisor list; or every value by its definition",
        words=("phi, tau, sigma", "multiplicative", "coprime product"),
        parity=_pts_product_parity,
        reference=lambda a, b: _pts_of(int(a.atom.value) * int(b.atom.value)),
        module="numtheory",
    )


# ---- square_residue_table (16.13), square_mod_verdict (16.20): the Lean ops' Python namesakes
#
# `square_residues` (8.1) and `square_mod_solvable` (8.2, 8.9) keep their emitters: a new emitter on a shared op
# changes the variant the draw key of every other lane of the op picks, so band 8's rows would move. These two
# ops reuse those emitters and add the API map's 16.13 and 16.20 calls: `sympy.quadratic_residues`,
# `sympy.legendre_symbol` (odd prime moduli) and `sympy.is_nthpow_residue`.


def _odd_prime(m) -> int:
    mv = _modulus(m)
    if mv == 2 or not sympy.isprime(mv):
        raise NotApplicable(f"the Legendre symbol reads an odd prime modulus, not {mv}")
    return mv


def _table_library(m) -> Prog:
    _modulus(m)
    return Prog((), f"sympy.quadratic_residues({m.py})")


def _table_legendre(m) -> Prog:
    _odd_prime(m)
    return Prog((), R.expr(f"{{r for r in range({m.py}) if sympy.legendre_symbol(r, {m.py}) != -1}}"))


_TABLE_FRAMES = ("Build the complete square table for modulus {m}.", "Enumerate the quadratic-residue table modulo {m}.",
                 "Square every residue class modulo {m} and collect the outputs.", "List all square residues modulo {m}.")


def _table_parity(rng: random.Random) -> R.Case:
    """16.13 `full_residue_table`'s four templates; moduli 3-60 (the lane draws 5-16, prime and composite)."""
    return R.Case(rng.choice(_TABLE_FRAMES).format(m=rng.randint(3, 60)), "square_residue_table(n1)")


@register
def square_residue_table() -> Op:
    return Op(
        name="square_residue_table",
        params=(("m", T("Int")),),
        result_type=T("Set[Int]"),
        python_emitters=(Emitter("{x ** 2 % m}", _squares_power), Emitter("{pow(x, 2, m)}", _squares_pow),
                         Emitter("residues with is_quad_residue", _squares_qr),
                         Emitter("residues with a sqrt_mod", _squares_sqrt_mod),
                         Emitter("quadratic_residues(m)", _table_library),
                         Emitter("residues whose Legendre symbol is not −1 (odd prime m)", _table_legendre)),
        comparator="set",
        why="the `square table` (`quadratic-residue table`, `square residues`, `square every residue`) modulo m: "
            "the squares of every residue, the residues the library calls quadratic residues, the library's own "
            "table, or the residues r with (r/m) ≠ −1 for an odd prime m",
        words=("square table", "quadratic-residue table", "square residues", "square every residue"),
        parity=_table_parity,
        reference=lambda m: str(sympy.FiniteSet(*{x * x % int(m.atom.value) for x in range(int(m.atom.value))})),
        module="numtheory",
    )


def _verdict_nthpow(a, m) -> Prog:
    _modulus(m)
    return Prog((), _verdict(f"sympy.is_nthpow_residue({a.py}, 2, {m.py})", SOLVABLE))


def _verdict_legendre(a, m) -> Prog:
    _odd_prime(m)
    return Prog((), _verdict(f"sympy.legendre_symbol({a.py}, {m.py}) != -1", SOLVABLE), consumed=("2",))


_TARGET_FRAMES = ("Is there an integer x with x^2 ≡ {a} (mod {m})? Answer solution exists or no solution.",
                  "Decide whether x^2 can hit {a} modulo {m}: solution exists or no solution?",
                  "Does the congruence x^2 ≡ {a} (mod {m}) have a solution? Answer solution exists or no solution.")


def _target_parity(rng: random.Random) -> R.Case:
    """16.20 `square_target`'s three templates and range (N-55): moduli 5-30, prime and composite, a < m."""
    m = rng.randint(5, 30)
    return R.Case(rng.choice(_TARGET_FRAMES).format(a=rng.randrange(m), m=m), "square_mod_verdict(n2, n3)")


@register
def square_mod_verdict() -> Op:
    return Op(
        name="square_mod_verdict",
        params=(("a", T("Int")), ("m", T("Int"))),
        result_type=T("Label"),
        python_emitters=_square_emitters(SOLVABLE) + (Emitter("is_nthpow_residue(a, 2, m)", _verdict_nthpow),
                                                      Emitter("legendre_symbol(a, m) ≠ −1 (odd prime m)",
                                                              _verdict_legendre)),
        comparator="label",
        why="whether x^2 ≡ a (mod m) does `have a solution` (`can hit`, `is there an integer`): `solution exists` or "
            "`no solution`, by the definition over every residue, the library's square root mod m or quadratic "
            "residue test, the library's n-th power residue test with n = 2, or the Legendre symbol for an odd "
            "prime m",
        words=("have a solution", "can hit", "is there an integer", "solution exists", "no solution"),
        parity=_target_parity,
        reference=lambda a, m: SOLVABLE[0] if int(a.atom.value) % int(m.atom.value) in {
            x * x % int(m.atom.value) for x in range(int(m.atom.value))} else SOLVABLE[1],
        module="numtheory",
    )
