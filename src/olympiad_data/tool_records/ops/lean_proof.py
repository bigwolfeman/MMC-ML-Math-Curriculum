"""Lean verdict ops of bands 24-27 (Spec 03 T-606, W-VD): the proof-machinery lanes whose guess names an outcome.

A verdict op (`kind="verdict"`) states one outcome of a decision about the instance the question writes: a
congruence system merges or has no solution (25.6), x² = k·y² has a positive solution or not (25.13, 26.9), a
plane configuration is degenerate or not, a point is on a line, segment or circle, two vectors are perpendicular
or parallel, a line meets a circle 0, 1 or 2 times (27.x). Every op here:

- reads its numbers from the question (`nN` references, as the template lane's `#k = sN` bind slots);
- DECIDES the outcome from those numbers, exactly (integers and `Fraction`s), and refuses a draw whose guess names
  another outcome (`verdict_disagrees`) or that no outcome of the lane describes (`verdict_undecided`): the
  statement is never chosen by reading the answer, and a false statement never reaches the kernel;
- returns the statement of the decided outcome, its proof, the statement of every other outcome of the lane at the
  same instance, and the lines that refute each of them given `t` (`lean.exclusivity`; a `P` / `¬ P` pair needs
  none, `lane_spec.negation_pair`).

`ops/lean.py` routes a verdict op only when `LEAN_OP_KINDS` holds `"verdict"` (W-LA's routing,
`ignored/spec03/w-la/needs/lean-verdict-op-lanes.patch`): `build(args, outcome, value)`, the outcome the guess
names and the `Lit`s of its holes. Until it lands the ops are defined in `VERDICTS` and not registered, so this
module imports in every tree and the lane blocks stay template lanes. The 13 trained verdict blocks and the three
`beside` 27.2 lanes (`on_circle`, `foot`, `midpoint`, which reuse the 27.16 ops) use these ops.

`verdict_op`, `check_decided`, `refuse_holes`, `signed_ints`, `signed_terms`, `prop_statement` and `build_verdict`
are the verdict-op helpers of every W-VD area module (`lean_counting.py` imports them), so one rule decides,
refuses and assembles a verdict.

The statements and proofs are the template lanes' (byte for byte on every admitted draw of seeds 1-400), except
the named fixes: lean-recipes.md §4 F-11 (27.16 `on_circle`, `midpoint`: `x ≠ y`, not `¬ x = y`), and two bind
slots the template read from the wrong question number (27.14 `q 1` from p's `y`; 25.6 the moduli from the
`\\gcd(a,b)` arguments), which agree with the question on every draw of seeds 1-400 and are read from their own
numbers here.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import gcd, isqrt

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    AND,
    ATOM,
    BINDER,
    LANE_TYPED,
    LEAN_OP_KINDS,
    NO_BINDERS,
    REL,
    Binders,
    LeanBuilt,
    LeanOpError,
    Lit,
    Statement,
    Term,
    _lean_op,
    crt,
    number_term,
    verdict,
)

E2 = "EuclideanSpace ℝ (Fin 2)"
_DIST_SQ = "norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]"
_DIST = "norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]"
_NOT_EQUIDISTANT = ("simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, "
                    "sq_nonneg] at {h}")
_REFUTE_TAUTO = "intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; tauto"
_REFUTE_LINARITH = "intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; linarith"


# ---------------------------------------------------------------- registration

@dataclass(frozen=True)
class VerdictOp:
    """A verdict op: its reference kinds, the Lean types of the holes of its valued outcome (`""`: none), the
    outcomes it decides (the lane's labels, `(value)` for a valued one), and `build(args, outcome, value)`."""

    name: str
    params: tuple
    hole_type: str
    outcomes: tuple
    build: object
    why: str


VERDICTS: dict = {}


def verdict_op(name: str, params: tuple, outcomes: tuple, why: str, hole_type: str = ""):
    """Define the verdict op `name`; register it with `ops/lean.py` when that module routes verdict ops."""
    def deco(fn):
        if name in VERDICTS:
            raise ValueError(f"duplicate verdict op {name!r}")
        VERDICTS[name] = VerdictOp(name, params, hole_type, tuple(outcomes), fn, why)
        if "verdict" in LEAN_OP_KINDS:
            _lean_op(name, params, LANE_TYPED, hole_type, why, kind="verdict")(fn)
        return fn
    return deco


def check_decided(op: str, outcome: str, decided: str | None, outcomes: tuple, why: str) -> None:
    """Refuse a draw whose guess is not the outcome the question's numbers decide."""
    if outcome not in outcomes:
        raise LeanOpError("verdict_outcome", f"{op} decides one of {list(outcomes)}, not {outcome!r}")
    if decided is None:
        raise LeanOpError("verdict_undecided", f"{op}: no outcome of the lane holds at this instance ({why})")
    if outcome != decided:
        raise LeanOpError("verdict_disagrees", f"{op}: the question's numbers decide {decided!r} ({why}); the guess "
                                               f"names {outcome!r}")


def refuse_holes(op: str, value) -> None:
    if value:
        raise LeanOpError("op_typing", f"{op} states a label outcome, which has no holes; got {len(value)}")


def signed_ints(op: str, args) -> list:
    """The signed integer each `nN` reference writes."""
    out = []
    for a in args:
        text = number_term(a).text
        try:
            out.append(int(text))
        except ValueError:
            raise LeanOpError("op_arg_type", f"{op}: {a.ref} {a.text!r} is not an integer") from None
    return out


def signed_terms(args) -> list:
    """Each `nN` reference as its signed Lean literal (the template's `sN`)."""
    return [number_term(a).text for a in args]


def _pt(x: str, y: str) -> str:
    return f"!₂[{x}, {y}]"


def prop_statement(text: str, binders: Binders = NO_BINDERS) -> Statement:
    return Statement("verdict", "prop", binders, (text,))


def _points(names: str, coords: list) -> Binders:
    """`(A B C : E²) (h1 : A = !₂[…]) …`: each named point and its defining equation."""
    b = NO_BINDERS.data(names, E2)
    for nm, (x, y) in zip(names.split(), coords):
        b = b.hyp(Term(f"{nm} = {_pt(x, y)}", REL))
    return b


def build_verdict(op: str, outcome: str, statements: dict, proofs: dict, refute: tuple | None) -> LeanBuilt:
    """The decided outcome's statement and proof, every other outcome's statement, and (unless the outcomes are
    a `P` / `¬ P` pair) the same refutation lines for each of them."""
    others = tuple((k, s) for k, s in statements.items() if k != outcome)
    refutes = () if refute is None else tuple((k, refute) for k, _ in others)
    return LeanBuilt(statements[outcome], tuple(proofs[outcome]), others=others, refutes=refutes)


# ---------------------------------------------------------------- 25.6: merge two congruences or refute the system

_NO_SOLUTION = "no solution"
_CRT_U = ("  intro v1 v2 h\n"
          "  have h1 : v1 % ?2 = ?1 := (t.1 _).1 ((h.1 _).2 (Nat.mod_eq_of_lt h.2))\n"
          "  have h2 : (v1 + v2) % ?2 = ?1 := "
          "(t.1 _).1 ((h.1 _).2 (by rw [Nat.add_mod_right]; exact Nat.mod_eq_of_lt h.2))\n"
          "  have h3 : ?1 % v2 = v1 := (h.1 _).1 ((t.1 _).2 (by decide +kernel))\n"
          "  have h4 : (?1 + ?2) % v2 = v1 := (h.1 _).1 ((t.1 _).2 (by decide +kernel))\n"
          "  have h5 : v2 ∣ ?2 := by simpa using (Nat.modEq_iff_dvd' (by norm_num)).1 (h3.trans h4.symm)\n"
          "  have h6 : ?2 ∣ v2 := by simpa using (Nat.modEq_iff_dvd' (by omega)).1 (h1.trans h2.symm)\n"
          "  have h7 : v1 < v2 := h.2\n"
          "  have h8 : v2 = ?2 := Nat.dvd_antisymm h5 h6\n"
          "  subst h8\n"
          "  omega")


def crt_merge(r1: int, m1: int, r2: int, m2: int) -> tuple | None:
    """(R, M) with x ≡ r1 (mod m1) ∧ x ≡ r2 (mod m2) ⟺ x ≡ R (mod M), 0 ≤ R < M; None when no x solves both."""
    g = gcd(m1, m2)
    if (r1 - r2) % g:
        return None
    m = m1 // g * m2
    # x = r1 + m1·k with m1·k ≡ r2 − r1 (mod m2): divide by g, invert m1/g modulo m2/g
    n = m2 // g
    k = ((r2 - r1) // g * pow(m1 // g, -1, n)) % n if n > 1 else 0
    return (r1 + m1 * k) % m, m


@verdict_op("crt_merge_or_refute", ("n",) * 4, (LS.VALUE_OUTCOME, _NO_SOLUTION),
             "two congruences x ≡ r₁ (mod m₁), x ≡ r₂ (mod m₂) merge into one class mod lcm(m₁, m₂) when "
             "gcd(m₁, m₂) divides r₁ − r₂ (`(∀ x : ℕ, system ↔ x % M = R) ∧ R < M`, `omega`), else the system is "
             "`↔ False` (question words: merge, solvable, common solution, residue class or no solution, gcd "
             "obstruction); refs: r₁, m₁, r₂, m₂", hole_type="ℕ ; ℕ")
def _crt_merge_or_refute(args, outcome, value):
    r1, m1, r2, m2 = signed_ints("crt_merge_or_refute", args)
    if min(m1, m2) < 1 or min(r1, r2) < 0:
        raise LeanOpError("op_arg_type", f"crt_merge_or_refute needs residues ≥ 0 and moduli ≥ 1, got {args}")
    merged = crt_merge(r1, m1, r2, m2)
    decided = _NO_SOLUTION if merged is None else LS.VALUE_OUTCOME
    check_decided("crt_merge_or_refute", outcome, decided, (LS.VALUE_OUTCOME, _NO_SOLUTION),
             f"gcd({m1}, {m2}) = {gcd(m1, m2)}, r₁ − r₂ = {r1 - r2}")
    tr1, tm1, tr2, tm2 = (Term(t, ATOM) for t in signed_terms(args))
    congs = [(tr1, tm1), (tr2, tm2)]
    refuted = crt("x", congs)
    if outcome == _NO_SOLUTION:
        refuse_holes("crt_merge_or_refute", value)
        open_value = crt("x", congs, (Lit("v1"), Lit("v2")))
        return LeanBuilt(refuted, ("intro x", "exact iff_false_intro (by omega)"),
                         others=((LS.VALUE_OUTCOME, open_value),),
                         refutes=((LS.VALUE_OUTCOME, ("rintro ⟨v1, v2, h1, h2⟩",
                                                      "exact (t v1).1 ((h1 v1).2 (Nat.mod_eq_of_lt h2))")),))
    if len(value) != 2:
        raise LeanOpError("op_typing", f"crt_merge_or_refute's value is (R, M), got {len(value)} hole(s)")
    got = tuple(int(v.text) for v in value)
    if got != merged:
        raise LeanOpError("value_disagrees", f"the system merges to {merged[0]} mod {merged[1]}; the guess is "
                                             f"{got[0]} mod {got[1]}")
    st = crt("x", congs, (value[0], value[1]))
    return LeanBuilt(st, ("refine ⟨fun x : ℕ => ?_, by norm_num⟩", "omega"), uniqueness_proof=_CRT_U,
                     others=((_NO_SOLUTION, refuted),),
                     refutes=((_NO_SOLUTION, ("exact fun h => (h ?1).1 ((t.1 ?1).2 (by decide +kernel))",)),))


# ---------------------------------------------------------------- 25.13, 26.9: x² = k·y² by descent, or a square k

_NO_POSITIVE = "∄ ℤ⁺ solution"
_DESCENT_INVALID = "descent invalid"


def _square_multiplier_verdict(op: str, args, outcome, value, coprime: bool) -> LeanBuilt:
    refuse_holes(op, value)
    (k,) = signed_ints(op, args)
    if k < 1:
        raise LeanOpError("op_arg_type", f"{op}: the multiplier is a positive integer, got {k}")
    root = isqrt(k)
    square = root * root == k
    if square:
        decided = _DESCENT_INVALID
    elif coprime:
        decided = _NO_POSITIVE if _is_prime(k) else None
    else:
        decided = _NO_POSITIVE if k == 2 else None
    check_decided(op, outcome, decided, (_NO_POSITIVE, _DESCENT_INVALID),
             f"{k} = {root}²" if square else f"{k} is not a square" + (", prime" if _is_prime(k) else ""))
    gcd_part = "Nat.gcd x y = 1 ∧ " if coprime else ""
    prop = Term(f"∃ x y : ℕ, 0 < x ∧ 0 < y ∧ {gcd_part}x ^ 2 = {k} * y ^ 2", BINDER)
    statements = {_NO_POSITIVE: verdict(prop, False), _DESCENT_INVALID: verdict(prop, True)}
    if outcome == _DESCENT_INVALID:
        proof = (f"exact ⟨{root}, 1, by decide +kernel⟩",)
    elif coprime:
        proof = ("rintro ⟨x, y, h1, h2, h3, h4⟩",
                 f"have h5 : Nat.Prime {k} := by decide +kernel",
                 f"obtain ⟨z, rfl⟩ := h5.dvd_of_dvd_pow (h4 ▸ dvd_mul_right {k} (y ^ 2))",
                 f"have h6 : y ^ 2 = {k} * z ^ 2 := by nlinarith",
                 f"have h7 : {k} ∣ y := h5.dvd_of_dvd_pow (h6 ▸ dvd_mul_right {k} (z ^ 2))",
                 f"exact absurd (Nat.eq_one_of_dvd_coprimes h3 (dvd_mul_right {k} z) h7) (by norm_num)")
    else:
        proof = ("rintro ⟨x, y, -, h1, h2⟩",
                 "induction x using Nat.strong_induction_on generalizing y with",
                 "| _ x ih =>",
                 f"  obtain ⟨z, rfl⟩ := Nat.prime_two.dvd_of_dvd_pow (h2 ▸ dvd_mul_right {k} (y ^ 2))",
                 f"  have h3 : y ^ 2 = {k} * z ^ 2 := by nlinarith",
                 "  exact ih y (by nlinarith) z (by nlinarith) h3")
    return build_verdict(op, outcome, statements, {outcome: proof}, None)


def _is_prime(n: int) -> bool:
    return n >= 2 and all(n % p for p in range(2, isqrt(n) + 1))


@verdict_op("coprime_square_descent", ("n",), (_NO_POSITIVE, _DESCENT_INVALID),
             "x² = k·y² with gcd(x, y) = 1 has no positive solution for a prime k (k divides x, then y: descent "
             "against the gcd), and has one, (√k, 1), for a square k (question words: positive integer solution, "
             "gcd(x,y)=1, descent, certify the verdict, multiplier); refs: k")
def _coprime_square_descent(args, outcome, value):
    return _square_multiplier_verdict("coprime_square_descent", args, outcome, value, coprime=True)


@verdict_op("even_square_descent", ("n",), (_NO_POSITIVE, _DESCENT_INVALID),
             "x² = 2y² has no positive solution (strong induction on x: x = 2z gives y² = 2z², a smaller "
             "solution), and x² = k·y² for a square k has (√k, 1) (question words: infinite descent, positive "
             "solution, x=ky family if k is a square); refs: k")
def _even_square_descent(args, outcome, value):
    return _square_multiplier_verdict("even_square_descent", args, outcome, value, coprime=False)


# ---------------------------------------------------------------- 27.x: plane configurations over ℝ², exact

def _cross(o: tuple, a: tuple, b: tuple) -> int:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _dot(o: tuple, a: tuple, b: tuple) -> int:
    return (a[0] - o[0]) * (b[0] - o[0]) + (a[1] - o[1]) * (b[1] - o[1])


def _d2(a: tuple, b: tuple) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _pairs(xs: list) -> list:
    return [tuple(xs[i:i + 2]) for i in range(0, len(xs), 2)]


def circumcenter(a: tuple, b: tuple, c: tuple) -> tuple | None:
    """The point equidistant from a, b, c (exact), or None when they are collinear."""
    det = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
    if det == 0:
        return None
    sa, sb, sc = (p[0] ** 2 + p[1] ** 2 for p in (a, b, c))
    return (Fraction(sa * (b[1] - c[1]) + sb * (c[1] - a[1]) + sc * (a[1] - b[1]), det),
            Fraction(sa * (c[0] - b[0]) + sb * (a[0] - c[0]) + sc * (b[0] - a[0]), det))


def equidistant_point(points: list) -> tuple | None:
    """A point Q with |P − Q| = |points[0] − Q| for every P (exact Gaussian elimination of the linear system
    2Q·(P − A) = |P|² − |A|²), or None when there is none."""
    a = points[0]
    rows = [[Fraction(2 * (p[0] - a[0])), Fraction(2 * (p[1] - a[1])),
             Fraction(p[0] ** 2 + p[1] ** 2 - a[0] ** 2 - a[1] ** 2)] for p in points[1:]]
    piv, r = [], 0
    for col in range(2):
        pr = next((i for i in range(r, len(rows)) if rows[i][col] != 0), None)
        if pr is None:
            continue
        rows[r], rows[pr] = rows[pr], rows[r]
        rows[r] = [x / rows[r][col] for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][col] != 0:
                f = rows[i][col]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
        piv.append(col)
        r += 1
    if any(row[0] == 0 and row[1] == 0 and row[2] != 0 for row in rows):
        return None
    q = [Fraction(0), Fraction(0)]
    for i, col in enumerate(piv):
        q[col] = rows[i][2]
    return tuple(q)


def _circumcenter_refine(op: str, a: tuple, b: tuple, c: tuple) -> str:
    """`refine ⟨!₂[x, y], ?_⟩` with the circumcenter of a, b, c (the template's `{= …}` slots, exact)."""
    q = circumcenter(a, b, c)
    if q is None:
        raise LeanOpError("verdict_undecided", f"{op}: A, B, C are collinear, so no circumcenter names the circle")
    return f"refine ⟨{_pt(LS.lean_rational(q[0]), LS.lean_rational(q[1]))}, ?_⟩"


# 27.1 ---------------------------------------------------------------------------------------------------------

_NONDEG = "nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²)"
_DEG_LINE = "degenerate: A∈line(BC)"
_DEG_CIRCLE = "degenerate: D∉circle(O,r²)"


@verdict_op("configuration_degeneracy", ("n",) * 11, (_NONDEG, _DEG_LINE, _DEG_CIRCLE),
             "a configuration is nondegenerate when A is off line BC (cross product ≠ 0), B ≠ C and D lies on the "
             "circle (|D − O|² = r²); each degenerate case fails one condition (question words: degenerate case, "
             "nondegeneracy, collinearity, coincidence, off-circle, recompute each precondition); refs: A, B, C, "
             "O, r², D")
def _configuration_degeneracy(args, outcome, value):
    op = "configuration_degeneracy"
    refuse_holes(op, value)
    v = signed_ints(op, args)
    a, b, c, o, d = (v[0], v[1]), (v[2], v[3]), (v[4], v[5]), (v[6], v[7]), (v[9], v[10])
    r2 = v[8]
    off_line, on_circle = _cross(a, b, c) != 0, _d2(d, o) == r2
    if b == c:
        decided = None
    else:
        by_case = {(True, True): _NONDEG, (False, True): _DEG_LINE, (True, False): _DEG_CIRCLE}
        decided = by_case.get((off_line, on_circle))
    check_decided(op, outcome, decided, (_NONDEG, _DEG_LINE, _DEG_CIRCLE),
             f"cross = {_cross(a, b, c)}, B {'=' if b == c else '≠'} C, |D − O|² = {_d2(d, o)}, r² = {r2}")
    t = signed_terms(args)
    binders = _points("A B C", [(t[0], t[1]), (t[2], t[3]), (t[4], t[5])])
    cross = "(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)"
    circ = f"dist ({_pt(t[9], t[10])} : {E2}) {_pt(t[6], t[7])} ^ 2"
    statements = {_NONDEG: prop_statement(f"{cross} ≠ 0 ∧ B ≠ C ∧ {circ} = {t[8]}", binders),
                  _DEG_LINE: prop_statement(f"{cross} = 0 ∧ B ≠ C ∧ {circ} = {t[8]}", binders),
                  _DEG_CIRCLE: prop_statement(f"{cross} ≠ 0 ∧ B ≠ C ∧ {circ} ≠ {t[8]}", binders)}
    proof = ("subst h1 h2 h3", "norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, PiLp.ext_iff, "
                               "Fin.forall_fin_two]")
    return build_verdict(op, outcome, statements, {outcome: proof}, (_REFUTE_TAUTO,))


# 27.2 ---------------------------------------------------------------------------------------------------------

_ON_LINE = "on_line(P,A,B)"
_BETWEEN = "between(P,A,B)"


@verdict_op("collinear_position", ("n",) * 6, (_ON_LINE, _BETWEEN),
             "a point P on line AB lies strictly between A and B when 0 < (P − A)·(B − A) < |B − A|², else outside "
             "the segment (question words: incidence claim, incidence relation, recompute exactly); refs: A, B, P")
def _collinear_position(args, outcome, value):
    op = "collinear_position"
    refuse_holes(op, value)
    a, b, p = _pairs(signed_ints(op, args))
    dot, ab = _dot(a, p, b), _d2(a, b)
    if _cross(a, p, b) != 0 or a == b:
        decided = None
    elif 0 < dot < ab:
        decided = _BETWEEN
    elif dot < 0 or dot > ab:
        decided = _ON_LINE
    else:
        decided = None  # P is A or B
    check_decided(op, outcome, decided, (_ON_LINE, _BETWEEN), f"cross = {_cross(a, p, b)}, (P − A)·(B − A) = {dot}, "
                                                         f"|B − A|² = {ab}")
    t = signed_terms(args)
    binders = _points("A B P", [(t[0], t[1]), (t[2], t[3]), (t[4], t[5])])
    col = "(P 0 - A 0) * (B 1 - A 1) - (P 1 - A 1) * (B 0 - A 0) = 0"
    dt = "(P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1)"
    statements = {_ON_LINE: prop_statement(f"{col} ∧ ({dt} < 0 ∨ dist B A ^ 2 < {dt})", binders),
                  _BETWEEN: prop_statement(f"{col} ∧ 0 < {dt} ∧ {dt} < dist B A ^ 2", binders)}
    return build_verdict(op, outcome, statements, {outcome: ("subst h1 h2 h3", _DIST_SQ)},
                  (f"exact fun h => absurd (h _ _ _ rfl rfl rfl) (by {_DIST_SQ})",))


# 27.3 ---------------------------------------------------------------------------------------------------------

_PERP = "u⟂v"
_PAR = "u∥v"


@verdict_op("direction_relation", ("n",) * 4, (_PERP, _PAR),
             "two direction vectors are perpendicular when u·v = 0 and parallel when the cross product u₀v₁ − u₁v₀ "
             "is 0 (question words: direction-vector identity, angle, parallel, or perpendicular rule); refs: u, v")
def _direction_relation(args, outcome, value):
    op = "direction_relation"
    refuse_holes(op, value)
    u0, u1, v0, v1 = signed_ints(op, args)
    perp, par = u0 * v0 + u1 * v1 == 0, u0 * v1 - u1 * v0 == 0
    decided = _PERP if perp and not par else (_PAR if par and not perp else None)
    check_decided(op, outcome, decided, (_PERP, _PAR), f"u·v = {u0 * v0 + u1 * v1}, u×v = {u0 * v1 - u1 * v0}")
    t = signed_terms(args)
    b = NO_BINDERS.data("u v", E2).hyp(Term(f"u = {_pt(t[0], t[1])}", REL)).hyp(Term(f"v = {_pt(t[2], t[3])}", REL))
    statements = {_PERP: prop_statement("u 0 * v 0 + u 1 * v 1 = 0", b),
                  _PAR: prop_statement("u 0 * v 1 - u 1 * v 0 = 0", b)}
    return build_verdict(op, outcome, statements, {outcome: ("subst h1 h2", "norm_num")},
                  ("exact fun h => absurd (h _ _ rfl rfl) (by norm_num)",))


# 27.5, 27.15: four points on one circle, no circle given ---------------------------------------------------------

def _concyclic(a: tuple, b: tuple, c: tuple, d: tuple) -> bool:
    return equidistant_point([a, b, c, d]) is not None


_CONCYCLIC = "concyclic(A,B,C,D)"
_NOT_CONCYCLIC = "not_concyclic(A,B,C,D)"


@verdict_op("concyclic_four", ("n",) * 8, (_CONCYCLIC, _NOT_CONCYCLIC),
             "four points are concyclic when one point Q is equidistant from all four: the circumcenter of A, B, C "
             "is the witness; otherwise the three equal-distance equations are inconsistent and `linarith` "
             "refutes them (question words: concyclic, directed-angle criterion, determinant leaf); refs: A, B, C, D")
def _concyclic_four(args, outcome, value):
    op = "concyclic_four"
    refuse_holes(op, value)
    a, b, c, d = _pairs(signed_ints(op, args))
    on = _concyclic(a, b, c, d)
    check_decided(op, outcome, _CONCYCLIC if on else _NOT_CONCYCLIC, (_CONCYCLIC, _NOT_CONCYCLIC),
             "a point equidistant from A, B, C, D " + ("exists" if on else "does not exist"))
    t = signed_terms(args)
    prop = Term(f"∃ Q : {E2}, ∀ P ∈ [{_pt(t[2], t[3])}, {_pt(t[4], t[5])}, {_pt(t[6], t[7])}], dist P Q = "
                f"dist ({_pt(t[0], t[1])} : {E2}) Q", BINDER)
    statements = {_CONCYCLIC: verdict(prop, True), _NOT_CONCYCLIC: verdict(prop, False)}
    if outcome == _CONCYCLIC:
        proof = (_circumcenter_refine(op, a, b, c), _DIST)
    else:
        proof = ("rintro ⟨Q, h1⟩", _NOT_EQUIDISTANT.format(h="h1"), "linarith [h1.1, h1.2.1, h1.2.2]")
    return build_verdict(op, outcome, statements, {outcome: proof}, None)


_CT = "cyclic(ABCD) ∧ tangent(A,⊙O)"
_CN = "cyclic(ABCD) ∧ ¬tangent(A,⊙O)"
_NT = "¬cyclic(ABCD) ∧ tangent(A,⊙O)"
_NN = "¬cyclic(ABCD) ∧ ¬tangent(A,⊙O)"


@verdict_op("concyclic_and_tangent", ("n",) * 13, (_CT, _CN, _NT, _NN),
             "two leaves decided apart and assembled: A, B, C, D concyclic (a point equidistant from all four), and "
             "the line AT tangent to the circle (O, r²) (cross(T − A, O − A)² − r²·|T − A|² = 0) (question words: "
             "two-leaf configuration, concyclic + tangent, decide each leaf, combine); refs: A, B, C, D, O, r², T")
def _concyclic_and_tangent(args, outcome, value):
    op = "concyclic_and_tangent"
    refuse_holes(op, value)
    v = signed_ints(op, args)
    a, b, c, d, o = _pairs(v[:10])
    r2, tt = v[10], (v[11], v[12])
    cyc = _concyclic(a, b, c, d)
    delta = _cross(a, tt, o) ** 2 - r2 * _d2(tt, a)
    decided = {(True, True): _CT, (True, False): _CN, (False, True): _NT, (False, False): _NN}[(cyc, delta == 0)]
    check_decided(op, outcome, decided, (_CT, _CN, _NT, _NN),
             f"concyclic: {cyc}, cross(T − A, O − A)² − r²·|T − A|² = {delta}")
    t = signed_terms(args)
    binders = _points("A O T", [(t[0], t[1]), (t[8], t[9]), (t[11], t[12])])
    cyc_text = (f"∃ Q : {E2}, ∀ P ∈ [{_pt(t[2], t[3])}, {_pt(t[4], t[5])}, {_pt(t[6], t[7])}], "
                "dist P Q = dist A Q")
    tan = f"((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - {t[10]} * dist T A ^ 2"
    statements = {_CT: prop_statement(f"({cyc_text}) ∧ {tan} = 0", binders),
                  _CN: prop_statement(f"({cyc_text}) ∧ {tan} ≠ 0", binders),
                  _NT: prop_statement(f"(¬ {cyc_text}) ∧ {tan} = 0", binders),
                  _NN: prop_statement(f"(¬ {cyc_text}) ∧ {tan} ≠ 0", binders)}
    head = ("subst h1 h2 h3", f"refine ⟨?_, by {_DIST_SQ}⟩")
    if cyc:
        proof = head + (_circumcenter_refine(op, a, b, c), _DIST)
    else:
        proof = head + ("rintro ⟨Q, h4⟩", _NOT_EQUIDISTANT.format(h="h4"), "linarith [h4.1, h4.2.1, h4.2.2]")
    return build_verdict(op, outcome, statements, {outcome: proof}, (_REFUTE_TAUTO,))


# 27.6: four points on a given circle -----------------------------------------------------------------------------

_CYCLIC = "cyclic(ABCD)"
_NOT_CYCLIC = "not_cyclic(ABCD)"


@verdict_op("cyclic_on_circle", ("n",) * 11, (_CYCLIC, _NOT_CYCLIC),
             "ABCD is cyclic on the given circle when every vertex has |P − O|² = r², each a `norm_num` "
             "evaluation (question words: cyclic, common circumcircle, concyclicity leaf); refs: O, r², A, B, C, D")
def _cyclic_on_circle(args, outcome, value):
    op = "cyclic_on_circle"
    refuse_holes(op, value)
    v = signed_ints(op, args)
    o, r2, pts = (v[0], v[1]), v[2], _pairs(v[3:])
    on = all(_d2(p, o) == r2 for p in pts)
    check_decided(op, outcome, _CYCLIC if on else _NOT_CYCLIC, (_CYCLIC, _NOT_CYCLIC),
             f"|P − O|² = {[_d2(p, o) for p in pts]}, r² = {r2}")
    t = signed_terms(args)
    verts = ", ".join(_pt(t[i], t[i + 1]) for i in range(3, 11, 2))
    prop = Term(f"∀ P ∈ [{verts}], dist P ({_pt(t[0], t[1])} : {E2}) ^ 2 = {t[2]}", BINDER)
    statements = {_CYCLIC: verdict(prop, True), _NOT_CYCLIC: verdict(prop, False)}
    return build_verdict(op, outcome, statements, {outcome: (_DIST_SQ,)}, None)


# 27.14: a line and a circle ----------------------------------------------------------------------------------------

_TANGENT, _SECANT, _DISJOINT = "tangent", "secant", "disjoint"


@verdict_op("line_circle_position", ("n",) * 7, (_TANGENT, _SECANT, _DISJOINT),
             "the line pq meets the circle (center, r²) twice, once or never as Δ = cross(q − p, center − p)² − "
             "r²·|q − p|² is < 0, = 0 or > 0 (question words: tangent, secant, or disjoint, recompute Δ, how many "
             "times does the line meet the circle); refs: p, q, center, r²")
def _line_circle_position(args, outcome, value):
    op = "line_circle_position"
    refuse_holes(op, value)
    v = signed_ints(op, args)
    p, q, c = _pairs(v[:6])
    r2 = v[6]
    if p == q:
        decided, delta = None, 0
    else:
        delta = _cross(p, q, c) ** 2 - r2 * _d2(q, p)
        decided = _TANGENT if delta == 0 else (_SECANT if delta < 0 else _DISJOINT)
    check_decided(op, outcome, decided, (_TANGENT, _SECANT, _DISJOINT), f"Δ = {delta}")
    t = signed_terms(args)
    binders = _points("p q center", [(t[0], t[1]), (t[2], t[3]), (t[4], t[5])])
    d = f"((q 0 - p 0) * (center 1 - p 1) - (q 1 - p 1) * (center 0 - p 0)) ^ 2 - {t[6]} * dist q p ^ 2"
    statements = {_TANGENT: prop_statement(f"{d} = 0", binders), _SECANT: prop_statement(f"{d} < 0", binders),
                  _DISJOINT: prop_statement(f"{d} > 0", binders)}
    return build_verdict(op, outcome, statements, {outcome: ("subst h1 h2 h3", _DIST_SQ)}, (_REFUTE_LINARITH,))


# 27.16 (and 27.2's beside lanes): incidence of one point --------------------------------------------------------------

_ON_CIRCLE, _OFF_CIRCLE = "on_circle(P, O)", "¬on_circle(P, O)"


@verdict_op("point_on_circle", ("n",) * 5, (_ON_CIRCLE, _OFF_CIRCLE),
             "P is on the circle (O, r²) exactly when |P − O|² = r², a `norm_num` evaluation (question words: is "
             "the point on the circle, center, squared radius); refs: P, O, r²")
def _point_on_circle(args, outcome, value):
    op = "point_on_circle"
    refuse_holes(op, value)
    px, py, ox, oy, r2 = signed_ints(op, args)
    on = (px - ox) ** 2 + (py - oy) ** 2 == r2
    check_decided(op, outcome, _ON_CIRCLE if on else _OFF_CIRCLE, (_ON_CIRCLE, _OFF_CIRCLE),
             f"|P − O|² = {(px - ox) ** 2 + (py - oy) ** 2}, r² = {r2}")
    t = signed_terms(args)
    lhs = f"dist ({_pt(t[0], t[1])} : {E2}) {_pt(t[2], t[3])} ^ 2"
    prop = Term(f"{lhs} = {t[4]}", REL, top=(lhs, "=", t[4]))
    statements = {_ON_CIRCLE: verdict(prop, True, negation="rel"), _OFF_CIRCLE: verdict(prop, False, negation="rel")}
    return build_verdict(op, outcome, statements, {outcome: (_DIST_SQ,)}, None)


_FOOT, _NOT_FOOT = "foot(F, Q, AB)", "¬foot(F, Q, AB)"


@verdict_op("perpendicular_foot", ("n",) * 8, (_FOOT, _NOT_FOOT),
             "F is the foot of the perpendicular from Q to line AB when F is on AB (cross product 0) and QF ⟂ AB "
             "(dot product 0) (question words: foot of the perpendicular, dropped from Q onto line AB); refs: A, B, "
             "Q, F")
def _perpendicular_foot(args, outcome, value):
    op = "perpendicular_foot"
    refuse_holes(op, value)
    a, b, q, f = _pairs(signed_ints(op, args))
    on_ab = _cross(a, f, b) == 0
    perp = (q[0] - f[0]) * (b[0] - a[0]) + (q[1] - f[1]) * (b[1] - a[1]) == 0
    check_decided(op, outcome, _FOOT if on_ab and perp else _NOT_FOOT, (_FOOT, _NOT_FOOT),
             f"F on AB: {on_ab}, QF ⟂ AB: {perp}")
    t = signed_terms(args)
    binders = _points("A B Q F", [(t[0], t[1]), (t[2], t[3]), (t[4], t[5]), (t[6], t[7])])
    prop = Term("(F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ "
                "(Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0", AND)
    statements = {_FOOT: verdict(prop, True, binders), _NOT_FOOT: verdict(prop, False, binders)}
    return build_verdict(op, outcome, statements, {outcome: ("subst h1 h2 h3 h4", "norm_num")}, None)


_MIDPOINT, _NOT_MIDPOINT = "midpoint(M, A, B)", "¬midpoint(M, A, B)"


@verdict_op("segment_midpoint", ("n",) * 6, (_MIDPOINT, _NOT_MIDPOINT),
             "M is the midpoint of AB exactly when M = (A + B) / 2, coordinate by coordinate (question words: "
             "midpoint, bisect the segment); refs: A, B, M")
def _segment_midpoint(args, outcome, value):
    op = "segment_midpoint"
    refuse_holes(op, value)
    a, b, m = _pairs(signed_ints(op, args))
    mid = 2 * m[0] == a[0] + b[0] and 2 * m[1] == a[1] + b[1]
    check_decided(op, outcome, _MIDPOINT if mid else _NOT_MIDPOINT, (_MIDPOINT, _NOT_MIDPOINT),
             f"2M = ({2 * m[0]}, {2 * m[1]}), A + B = ({a[0] + b[0]}, {a[1] + b[1]})")
    t = signed_terms(args)
    lhs, rhs = f"({_pt(t[4], t[5])} : {E2})", f"midpoint ℝ {_pt(t[0], t[1])} {_pt(t[2], t[3])}"
    prop = Term(f"{lhs} = {rhs}", REL, top=(lhs, "=", rhs))
    statements = {_MIDPOINT: verdict(prop, True, negation="rel"), _NOT_MIDPOINT: verdict(prop, False, negation="rel")}
    return build_verdict(op, outcome, statements,
                  {outcome: ("norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]",)}, None)
