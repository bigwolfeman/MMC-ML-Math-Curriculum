"""Lean ops of the rounded-closure stages 46.1-49.6 (Spec 03, W-RC46).

Bands 46-49 are the last `rounded_closure` six-packs (`generators/rounded_closure_bandc.py`): finite maps on
{0..n-1}, finite functional equations, synthetic-geometry closures and transform geometry. Their questions write
the data in prose (`f=[2,3,1,0] on \\{0..3\\}`, `PA=5 (tangent)`, `A=[−4,3]`) and no `$...$` span, so every op
reads question numbers (`nN`) and structures (`dN`), checks that each number sits where the stage's object writes
it (`op_arg_type` otherwise), computes the answer and refuses a guess that names another (`value_disagrees`,
`verdict_disagrees`). A false statement never reaches the kernel.

| op | stage | statement |
|---|---|---|
| `table_composition_value` | 46.1 | `(((![f] : Fin n → Fin n) ∘ ![g]) x).val = ?1` |
| `involution_fixed_points` | 46.2 | `Function.Involutive f ∧ (Finset.univ.filter (Function.IsFixedPt f)).card = ?1` |
| `injective_or_collision` | 46.3 | `Function.Injective f ∧ ∀ i j, i < j → f i ≠ f j`, or `¬ Function.Injective f` and the one colliding pair (41.1's witness form) |
| `permutation_cycle_length` | 46.6 | `Function.Bijective f ∧ Function.minimalPeriod f s = ?1` |
| `additive_hom_value` | 47.1 | `(f k).val = ?1` for every additive `f : ZMod m →+ ZMod m` with `f 1 = c` |
| `power_residue_value` | 47.2 | `a ^ e % m = ?1` (the §5.6 modular-power form) |
| `forced_period` | 47.3 | `IsLeast {v : ℕ \\| 0 < v ∧ ∀ f : ℤ → ℤ, Periodic f p → Periodic f q → Periodic f v} ?1` |
| `involutive_scalar_count` | 47.5 | `(Finset.univ.filter fun t : ZMod m => ∀ x : ZMod m, t * (t * x) = x).card = ?1` |
| `lattice_points_on_circle` | 48.1 | `([(x, y), ...].countP fun p : ℤ × ℤ => (p.1 - a) ^ 2 + (p.2 - b) ^ 2 = r²) = ?1` |
| `tangent_secant_far` | 48.2 | `dist P C = ?1` for the tangent PA and the secant PBC: 10.5's `tangent_secant_whole` in the question's letters (§5.2) |
| `parallel_scale_or_cross` | 48.3 | `¬ LinearIndependent ℚ ![u, v] ∧ v = ?1 • u`, or `LinearIndependent ℚ ![u, v] ∧ det = ?1` (33.1's form) |
| `midpoint_and_centroid` | 48.5 | `midpoint ℝ A B = !₂[?1, ?2] ∧ Finset.univ.centroid ℝ ![A, B, C] = !₂[?3, ?4]` |
| `triangle_centroid` | 48.6 | `Finset.univ.centroid ℝ ![A, B, C] = !₂[?1, ?2]` |
| `center_of_mass_1d` | 49.3 | `Finset.univ.centerMass (![m] : Fin n → ℚ) (![x] : Fin n → ℚ) = ?1` |
| `root_power_angle_deg` | 49.4 | `toIcoMod Real.two_pi_pos 0 (2 * π * k / n) = ?1 * π / 180` (the 11.x root-angle form, in degrees) |
| `homothety_chain` | 49.5 | `AffineMap.homothety (0 : ℝ) s₂ (AffineMap.homothety (0 : ℝ) s₁ x) = ?1` |

Reused, not redefined (STYLE §5.6, one op per concept): 48.4 `triangle_angle_sum` and 49.2
`inversion_image_distance` (`lean_geometry.py`). Shared, not copied: the collision witness of 46.3 is 41.1's
(`lean_closure_a._one_collision`, `_collision_parts`, `_collision_u`), and the guess readers, printers and map
binders are W-RC41's too. `tangent_secant_far` states 10.5's `tangent_secant_whole` in 48.2's letters (its why text
gives the reason). The Python lane of these bands (46.5, the orbit) is in `ops/closure_b.py`.

A finite map is the binder `(f : Fin n → Fin n) (h1 : f = ![...])` when the statement uses it twice or more, and
`![...]` written in place when it uses it once (L68), as W-RC41's 41.1 (`lean_closure_a.py`) writes it. The domain
`{0..n-1}` is the type `Fin n`; its `0` is the lane's `wording: 0`.
"""
from __future__ import annotations

import math
from fractions import Fraction

from olympiad_data.tool_records.ops.lean import (
    LANE_TYPED,
    NO_BINDERS,
    REL,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _h,
    _lean_op,
    _one,
    _statement,
)
from olympiad_data.tool_records.ops.lean_closure_a import (
    _collision_parts,
    _collision_u,
    _disagree,
    _guess,
    _ints,
    _lit,
    _map_binders,
    _one_collision,
    _vector,
)
from olympiad_data.tool_records.ops.lean_geometry import (
    _TS_LEMMA,
    _groups,
    _pos_lengths,
    _s,
    _sv,
    _tangent_secant_pin,
    _value_figure,
)
from olympiad_data.tool_records.ops.lean_proof import E2, check_decided, signed_ints

_U_EQ_SECOND = "  intro v1 h\n  exact (h _ rfl).2.symm.trans (t _ rfl).2"


# ---------------------------------------------------------------- shared checks
#
# The guess reading (`_guess`, `_disagree`), the literal printers (`_lit`, `_vector`), the structure reader (`_ints`),
# the map binders and the collision witness are W-RC41's (`lean_closure_a.py`, the same generator family), imported
# so the two modules cannot drift.

def _table(op: str, atom) -> list:
    """A finite map on {0..n-1} written as its value list: every value is an input of the domain."""
    images = _ints(op, atom, "ℕ")
    n = len(images)
    if any(not 0 <= x < n for x in images):
        raise LeanOpError("op_arg_type", f"{op}: the table {images} leaves {{0..{n - 1}}}")
    return images


def _one_number(op: str, ref) -> int:
    (x,) = signed_ints(op, [ref])
    return x


# ---------------------------------------------------------------- 46.1: a composition of two tables

@_lean_op("table_composition_value", ("d", "d", "n"), LANE_TYPED, "ℕ",
          "the composition f ∘ g of two tables on {0..n−1} at x is f (g x): `Function.comp` over `Fin n`, decided "
          "(question words: evaluate the composition f(g(x)), f=[…], g=[…] on {0..n−1}, x); refs: f, g, x")
def _table_composition_value(args, value):
    op = "table_composition_value"
    f, g = _table(op, args[0]), _table(op, args[1])
    x = _one_number(op, args[2])
    n = len(f)
    if len(g) != n or not 0 <= x < n:
        raise LeanOpError("op_arg_type", f"{op}: f {f}, g {g} and x = {x} are not maps and a point of one domain")
    _disagree(op, [f[g[x]]], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"((({_vector(f)} : Fin {n} → Fin {n}) ∘ {_vector(g)}) {x}).val = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",))


# ---------------------------------------------------------------- 46.2: an involution and its fixed points

@_lean_op("involution_fixed_points", ("d",), LANE_TYPED, "ℕ",
          "a table f on {0..n−1} is an involution when f (f x) = x for every x (`Function.Involutive`, decided over "
          "`Fin n`), and its fixed points are `Finset.univ.filter (Function.IsFixedPt f)`, counted (question words: "
          "verify f is an involution, count fixed points); ref: the table f")
def _involution_fixed_points(args, value):
    op = "involution_fixed_points"
    f = _table(op, args[0])
    n = len(f)
    if any(f[f[x]] != x for x in range(n)):
        raise LeanOpError("op_arg_type", f"{op}: the table {f} is not an involution, which the question claims")
    _disagree(op, [sum(1 for x in range(n) if f[x] == x)], _guess(op, value, 1))
    st = _statement("value", "eqs", _map_binders(n, f),
                    ("Function.Involutive f ∧ (Finset.univ.filter (Function.IsFixedPt f)).card = ", _h(1)),
                    _one(value), "ℕ")
    proof = ("subst h1", "exact ⟨by unfold Function.Involutive; decide +kernel, by decide +kernel⟩")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ_SECOND)


# ---------------------------------------------------------------- 46.3: injective, or the one colliding pair

_INJECTIVE, _COLLISION = "injective", "collision@$0,$1"


@_lean_op("injective_or_collision", ("d",), LANE_TYPED, "ℕ",
          "a table f on {0..n−1} is injective exactly when no two inputs share a value (`Function.Injective`, "
          "decided over `Fin n`); else the one pair i < j with f i = f j is the collision witness, in the 41.1 "
          "witness form `∀ i j, i < j → (f i = f j ↔ i.val = a ∧ j.val = b)` (`lean_closure_a._collision_parts`) "
          "(question words: decide injectivity, giving a collision witness if it fails); ref: the table f. A table "
          "with two or more colliding pairs has no one witness and is refused. Not 41.1's `inverse_or_collision`: "
          "that op's other outcome is the inverse value at a query the question states, and 46.3 states no query "
          "and asks for the injectivity claim", kind="verdict")
def _injective_or_collision(args, outcome, value):
    op = "injective_or_collision"
    f = _table(op, args[0])
    n = len(f)
    pair = _one_collision(op, f)
    check_decided(op, outcome, _COLLISION if pair else _INJECTIVE, (_INJECTIVE, _COLLISION),
                  f"{len(set(f))} distinct values on {n} inputs")
    b = _map_binders(n, f)
    # the binder f is used twice in both outcomes (L68), so the injective outcome states the claim and its
    # certificate in the witness clause's shape: no pair i < j collides
    injective = _statement("verdict", "prop", b, (f"Function.Injective f ∧ ∀ i j : Fin {n}, i < j → f i ≠ f j",))

    def collision(vals):
        return _statement("value", "eqs", b, _collision_parts("¬ Function.Injective f ∧ ", n), vals, "ℕ ; ℕ")

    if outcome == _INJECTIVE:
        if value:
            raise LeanOpError("op_typing", f"{op}: `injective` is a label outcome, which has no holes")
        refute = ("rintro ⟨v1, v2, h2⟩", "exact (h2 _ rfl).1 (t _ rfl).1")
        return LeanBuilt(injective, ("subst h1", "decide +kernel"),
                         others=((_COLLISION, collision([Lit("0"), Lit("0")])),), refutes=((_COLLISION, refute),))
    i, j = pair
    _disagree(op, [i, j], _guess(op, value, 2))
    refute = ("intro h2", "exact (t _ rfl).1 (h2 _ rfl).1")
    return LeanBuilt(collision(value), ("subst h1", "decide +kernel"), uniqueness_proof=_collision_u(i, j),
                     others=((_INJECTIVE, injective),), refutes=((_INJECTIVE, refute),))


# ---------------------------------------------------------------- 46.6: the cycle length of a point of a permutation

@_lean_op("permutation_cycle_length", ("d", "n"), LANE_TYPED, "ℕ",
          "a table f on {0..n−1} is a permutation when it is bijective (decided over `Fin n`), and the cycle length "
          "of s is `Function.minimalPeriod f s`: s is a periodic point of period L, and no smaller positive j "
          "returns to s (`IsPeriodicPt.minimalPeriod_le`, `isPeriodicPt_minimalPeriod`) (question words: show f is "
          "a permutation, then give the cycle length of the start); refs: the table f, the start s")
def _permutation_cycle_length(args, value):
    op = "permutation_cycle_length"
    f = _table(op, args[0])
    s = _one_number(op, args[1])
    n = len(f)
    if sorted(f) != list(range(n)) or not 0 <= s < n:
        raise LeanOpError("op_arg_type", f"{op}: the table {f} is not a permutation of {{0..{n - 1}}} with s = {s}")
    length, x = 1, f[s]
    while x != s:
        length, x = length + 1, f[x]
    _disagree(op, [length], _guess(op, value, 1))
    st = _statement("value", "eqs", _map_binders(n, f),
                    (f"Function.Bijective f ∧ Function.minimalPeriod f {s} = ", _h(1)), _one(value), "ℕ")
    proof = (f"have h2 : Function.IsPeriodicPt f {length} {s} := by subst h1; decide +kernel",
             f"have h3 : ∀ j < {length}, 0 < j → ¬ Function.IsPeriodicPt f j {s} := by subst h1; decide +kernel",
             "refine ⟨by subst h1; decide +kernel, le_antisymm (h2.minimalPeriod_le (by norm_num)) ?_⟩",
             f"exact not_lt.1 fun h4 => h3 _ h4 (h2.minimalPeriod_pos (by norm_num)) "
             f"(Function.isPeriodicPt_minimalPeriod f {s})")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ_SECOND)


# ---------------------------------------------------------------- 47.1: an additive map of ZMod m

@_lean_op("additive_hom_value", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "an additive f on ℤ/m is fixed by f(1): f k = f (k • 1) = k • f 1 (`map_nsmul`), so f k = c·k mod m for "
          "every `f : ZMod m →+ ZMod m` with f 1 = c (question words: classify the additive FE, evaluate f at the "
          "query, additive f on Z_m, f(1)=c, query k); refs: m, the 1 of f(1), c, k")
def _additive_hom_value(args, value):
    op = "additive_hom_value"
    m, one, c, k = signed_ints(op, args)
    if one != 1 or m < 2 or not 0 <= c < m or not 0 <= k < m:
        raise LeanOpError("op_arg_type", f"{op}: m = {m}, f({one}) = {c}, k = {k} is not an additive map of Z_m "
                                         "stated at 1")
    _disagree(op, [c * k % m], _guess(op, value, 1))
    b = NO_BINDERS.data("f", f"ZMod {m} →+ ZMod {m}").hyp(Term(f"f 1 = {c}", REL))
    st = _statement("value", "eq", b, (f"(f {k}).val = ", _h(1)), _one(value), "ℕ")
    proof = (f"have h2 : ({k} : ZMod {m}) = ({k} : ℕ) • (1 : ZMod {m}) := by decide +kernel",
             "rw [h2, map_nsmul, h1]", "decide +kernel")
    u = (f"  intro v1 h\n  exact (h (AddMonoidHom.mulLeft {c}) (by decide +kernel)).symm.trans "
         "(t _ (by decide +kernel))")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 47.2: a power residue

@_lean_op("power_residue_value", ("n", "n", "n"), LANE_TYPED, "ℕ",
          "the multiplicative FE f(x) = x^e on ℤ/m at a is the residue a^e mod m, `a ^ e % m = r` (the STYLE §5.6 "
          "modular-power form), decided (question words: evaluate the multiplicative FE at the query, f(x)=x^e on "
          "Z_m, e, query a); refs: m, e, a")
def _power_residue_value(args, value):
    op = "power_residue_value"
    m, e, a = signed_ints(op, args)
    if m < 2 or e < 1 or not 0 <= a < m:
        raise LeanOpError("op_arg_type", f"{op}: m = {m}, e = {e}, a = {a} is not a power of a residue of Z_m")
    _disagree(op, [pow(a, e, m)], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"{a} ^ {e} % {m} = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",))


# ---------------------------------------------------------------- 47.3: the forced period of two periods

def _bezout(p: int, q: int) -> tuple:
    """(a, b) with a·p + b·q = gcd(p, q), from the extended Euclidean algorithm."""
    r0, r1, a0, a1, b0, b1 = p, q, 1, 0, 0, 1
    while r1:
        k = r0 // r1
        r0, r1, a0, a1, b0, b1 = r1, r0 - k * r1, a1, a0 - k * a1, b1, b0 - k * b1
    return a0, b0


def _multiple(h: str, c: int) -> str:
    """The period hypothesis `h` times the positive integer c: `h` itself for c = 1, else `(h.int_mul c)`."""
    return h if c == 1 else f"({h}.int_mul {c})"


def _zarg(x: int) -> str:
    return f"({x})" if x < 0 else str(x)


@_lean_op("forced_period", ("n", "n"), LANE_TYPED, "ℕ",
          "every function with periods p and q has period gcd(p, q) (Bezout: a·p − b·q = g with a, b > 0, "
          "`Periodic.int_mul`, `Periodic.sub_period`), and no smaller positive period is forced: the indicator of "
          "g ∣ x has periods p and q and least period g; the least forced period is an `IsLeast` (question words: "
          "smallest forced period from the two competing periods, periods p, q); refs: p, q")
def _forced_period(args, value):
    op = "forced_period"
    p, q = signed_ints(op, args)
    if p < 1 or q < 1:
        raise LeanOpError("op_arg_type", f"{op}: the periods {p}, {q} are not positive")
    g = math.gcd(p, q)
    _disagree(op, [g], _guess(op, value, 1))
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{v : ℕ | 0 < v ∧ ∀ f : ℤ → ℤ, Function.Periodic f {p} → Function.Periodic f {q} → "
                     "Function.Periodic f v} ", _h(1)), _one(value), "ℕ")
    if g == p:
        member = ("  exact_mod_cast h1",)
    elif g == q:
        member = ("  exact_mod_cast h2",)
    else:
        a, b = _bezout(p, q)  # one coefficient is positive and the other negative, since g < p and g < q
        (pos, cp), (neg, cn) = sorted((("h1", a), ("h2", b)), key=lambda t: -t[1])
        member = (f"  have h3 := {_multiple(pos, cp)}.sub_period {_multiple(neg, -cn)}",
                  "  norm_num at h3", "  exact_mod_cast h3")
    if g == 1:
        least = ("· intro v h4", "  exact h4.1")
    else:
        least = ("· intro v h4",
                 f"  have h5 := h4.2 (fun x : ℤ => if ({g} : ℤ) ∣ x then 1 else 0) "
                 f"(fun x : ℤ => by simp only [dvd_add_left (show ({g} : ℤ) ∣ {p} by norm_num)]) "
                 f"(fun x : ℤ => by simp only [dvd_add_left (show ({g} : ℤ) ∣ {q} by norm_num)])",
                 "  have h6 := h5 0",
                 "  simp only [zero_add, dvd_zero, if_true] at h6",
                 f"  have h7 : ({g} : ℤ) ∣ (v : ℤ) := by",
                 "    by_contra h8",
                 "    simp [h8] at h6",
                 "  exact_mod_cast Int.le_of_dvd (by exact_mod_cast h4.1) h7")
    proof = ("constructor", "· refine ⟨by norm_num, fun (f : ℤ → ℤ) h1 h2 => ?_⟩", *member, *least)
    return LeanBuilt(st, proof)


# ---------------------------------------------------------------- 47.5: the scalars t with t·(t·x) = x on ZMod m

@_lean_op("involutive_scalar_count", ("n",), LANE_TYPED, "ℕ",
          "f(x) = t·x on ℤ/m satisfies f(f(x)) = x for every x exactly for the t in the filter of `ZMod m` by "
          "`∀ x, t * (t * x) = x`, counted by `decide` (question words: count the parameters t making the FE "
          "consistent, f(x)=t·x on Z_m, condition f(f(x))=x); ref: m")
def _involutive_scalar_count(args, value):
    op = "involutive_scalar_count"
    (m,) = signed_ints(op, args)
    if not 2 <= m <= 60:
        raise LeanOpError("op_arg_type", f"{op}: the modulus {m} is outside 2..60 (`decide` checks m² products)")
    _disagree(op, [sum(1 for t in range(m) if t * t % m == 1)], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(Finset.univ.filter fun t : ZMod {m} => ∀ x : ZMod {m}, t * (t * x) = x).card = ", _h(1)),
                    _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",))


# ---------------------------------------------------------------- 48.1: the listed lattice points on a circle

def _point_list(op: str, atom) -> list:
    """The integer points of a nested structure `[[3,1],[1,3],[−1,3]]`, in question order."""
    node = getattr(atom, "node", None)
    if node is None or node[0] != "group" or node[1] != "[" or node[2] or not node[3]:
        raise LeanOpError("op_arg_type", f"{op}: {getattr(atom, 'ref', atom)!r} is not a list of points")
    out = []
    for item in node[3]:
        if item[0] != "group" or len(item[3]) != 2 or any(x[:2] != ("atom", "number") for x in item[3]):
            raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r}: {item!r} is not a point (x, y)")
        try:
            out.append(tuple(int(x[2].replace("−", "-")) for x in item[3]))
        except ValueError:
            raise LeanOpError("op_arg_type",
                              f"{op}: {atom.ref} {atom.text!r}: a coordinate is not an integer") from None
    return out


@_lean_op("lattice_points_on_circle", ("d", "n", "d"), LANE_TYPED, "ℕ",
          "a point (x, y) lies on the circle with centre (a, b) and squared radius r² exactly when "
          "(x − a)² + (y − b)² = r²; the listed points that do are `List.countP` of that test over ℤ × ℤ, decided "
          "(question words: how many of the points lie on the circle, center O=(a,b), radius²=r², points=[…]); "
          "refs: the centre, r², the points")
def _lattice_points_on_circle(args, value):
    op = "lattice_points_on_circle"
    center = _ints(op, args[0], "ℤ")
    r2 = _one_number(op, args[1])
    pts = _point_list(op, args[2])
    if len(center) != 2 or r2 < 1:
        raise LeanOpError("op_arg_type", f"{op}: centre {center} and r² = {r2} are not a circle")
    a, b = center
    _disagree(op, [sum(1 for x, y in pts if (x - a) ** 2 + (y - b) ** 2 == r2)], _guess(op, value, 1))
    listed = "[" + ", ".join(f"({x}, {y})" for x, y in pts) + "]"
    test = f"(p.1 - {_zarg(a)}) ^ 2 + (p.2 - {_zarg(b)}) ^ 2 = {r2}"
    st = _statement("value", "eq", NO_BINDERS, (f"({listed}.countP fun p : ℤ × ℤ => {test}) = ", _h(1)),
                    _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",))


# ---------------------------------------------------------------- 48.2: the tangent-secant power in the letters A, B, C

_TS_FIG_ABC = ("(s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C : EuclideanSpace ℝ (Fin 2)) "
               "(h1 : B ∈ s) (h2 : C ∈ s) (h3 : P ∈ line[ℝ, B, C]) (h4 : s.IsTangentAt A line[ℝ, P, A])")


@_value_figure("tangent_secant_far", ("n", "n"), "ℝ",
               "tangent-secant: PA² = PB·PC for the tangent PA and the secant through B and C, "
               "`Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant`, solved for PC, the whole secant from P to the "
               "far point (question words: compute PC from the tangent-secant power relation, PA (tangent), PB "
               "(secant near)); refs: PA, PB. The concept, statement form, lemma, proof and `u` pin are 10.5's "
               "`tangent_secant_whole` (STYLE §5.6; the lemma and the pin are imported from it). It is a separate "
               "op only because STYLE §5.2 binds the question's names and an op reads no letters: 10.5 writes T "
               "for the point of tangency and A, B for the secant, 48.2 writes A and B, C. It also refuses PB ≥ PA, "
               "where B is not the near point the question names")
def _tangent_secant_far(args, value):
    t, a = _sv(args[0]), _sv(args[1])
    _pos_lengths("tangent_secant_far", t, a)
    if a >= t:
        raise LeanOpError("op_arg_type", f"tangent_secant_far: the near segment PB = {a} is not shorter than the "
                                         f"tangent PA = {t}, so B is not the near point of the secant")
    b = t ** 2 / a
    sig = f"{_TS_FIG_ABC} (h5 : dist P A = {_s(args[0])}) (h6 : dist P B = {_s(args[1])})"
    proof = (_TS_LEMMA, "rw [h5, h6] at h7", "linarith")
    u = _tangent_secant_pin(t, a, b,
                            "  exact (h _ _ _ _ _ h1 h2 h3 h4 h5 h6).symm.trans (t _ _ _ _ _ h1 h2 h3 h4 h5 h6)")
    return _groups(sig), ("dist P C = ", _h(1)), b, proof, u


# ---------------------------------------------------------------- 48.3: parallel with a scale, or the cross value

_PARALLEL, _CROSS = "$0", "not_parallel:cross=$0"


@_lean_op("parallel_scale_or_cross", ("d", "d"), LANE_TYPED, "ℚ",
          "two directions u, v of ℚ² are parallel exactly when they are linearly dependent: then v = k • u (the "
          "combination k • u − v = 0); else they are independent and the cross value u₀v₁ − u₁v₀ is the "
          "determinant of the rows u, v, not 0 (`LinearIndependent.pair_iff`); the 33.1 statement in the letters u, "
          "v (question words: are the directions parallel (give the scale factor), else the cross value, direction "
          "u, v); refs: u, v", kind="verdict")
def _parallel_scale_or_cross(args, outcome, value):
    op = "parallel_scale_or_cross"
    u, v = _ints(op, args[0], "ℤ"), _ints(op, args[1], "ℤ")
    if len(u) != 2 or len(v) != 2 or u == [0, 0]:
        raise LeanOpError("op_arg_type", f"{op}: u = {u}, v = {v} are not two directions of the plane")
    cross = u[0] * v[1] - u[1] * v[0]
    check_decided(op, outcome, _CROSS if cross else _PARALLEL, (_PARALLEL, _CROSS), f"u₀v₁ − u₁v₀ = {cross}")
    b = (NO_BINDERS.data("u v", "Fin 2 → ℚ").hyp(Term(f"u = {_vector(u)}", REL))
         .hyp(Term(f"v = {_vector(v)}", REL)))

    def dependent(vals):
        return _statement("value", "eqs", b, ("¬ LinearIndependent ℚ ![u, v] ∧ v = (", _h(1), " : ℚ) • u"), vals, "ℚ")

    def independent(vals):
        return _statement("value", "eqs", b, ("LinearIndependent ℚ ![u, v] ∧ (Matrix.of ![u, v]).det = ", _h(1)),
                          vals, "ℚ")

    if outcome == _CROSS:
        _disagree(op, [cross], _guess(op, value, 1))
        proof = ("subst h1 h2", "refine ⟨?_, by norm_num [Matrix.det_fin_two_of]⟩", "rw [LinearIndependent.pair_iff]",
                 "intro s r h3", "have h4 := congrFun h3 0", "have h5 := congrFun h3 1", "simp at h4 h5",
                 "constructor <;> linarith")
        u_ = "  intro v1 h\n  exact (h _ _ rfl rfl).2.symm.trans (t _ _ rfl rfl).2"
        refute = ("rintro ⟨v1, h3⟩", "exact (h3 _ _ rfl rfl).1 (t _ _ rfl rfl).1")
        return LeanBuilt(independent(value), proof, uniqueness_proof=u_,
                         others=((_PARALLEL, dependent([Lit("0")])),), refutes=((_PARALLEL, refute),))
    # u ≠ 0 and u₀v₁ = u₁v₀, so v = k·u with k = v_j / u_j at the first j where u_j ≠ 0
    j = 0 if u[0] != 0 else 1
    k = Fraction(v[j], u[j])
    _disagree(op, [k], _guess(op, value, 1))
    proof = ("subst h1 h2", "refine ⟨fun h3 => ?_, by ext i; fin_cases i <;> norm_num⟩",
             "rw [LinearIndependent.pair_iff] at h3",
             f"have h4 := h3 {_par(k)} (-1) (by ext i; fin_cases i <;> norm_num)", "norm_num at h4")
    u_ = (f"  intro v1 h\n  have h3 := congrFun ((h _ _ rfl rfl).2.symm.trans (t _ _ rfl rfl).2) {j}\n"
          "  norm_num at h3\n  linarith")
    refute = ("rintro ⟨v1, h3⟩", "exact (t _ _ rfl rfl).1 (h3 _ _ rfl rfl).1")
    return LeanBuilt(dependent(value), proof, uniqueness_proof=u_,
                     others=((_CROSS, independent([Lit("0")])),), refutes=((_CROSS, refute),))


def _par(q: Fraction) -> str:
    """A rational in operand position: parenthesized when negative or a fraction."""
    return _lit(q) if q >= 0 and q.denominator == 1 else f"({_lit(q)})"


# ---------------------------------------------------------------- 48.5, 48.6: the midpoint of AB and the centroid

def _point(op: str, atom) -> tuple:
    xs = _ints(op, atom, "ℤ")
    if len(xs) != 2:
        raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r} is not a point (x, y)")
    return tuple(xs)


def _e2(p: tuple) -> str:
    return f"!₂[{p[0]}, {p[1]}]"


_CENTROID_SIMP = ("norm_num [Finset.centroid_def, Finset.affineCombination_eq_linear_combination, Finset.centerMass, "
                  "Fin.sum_univ_succ, Finset.centroidWeights]")


def _coords_u(holes: int, conjuncts: int, apply: str) -> str:
    """`u` of a statement that writes points `!₂[?1, ?2]`: each coordinate read off with `congrArg`."""
    lines = [f"  intro {' '.join(f'v{k}' for k in range(1, holes + 1))} h"]
    ks = []
    for c in range(conjuncts):
        part = "" if conjuncts == 1 else (".1" if c == 0 else ".2")
        lines.append(f"  have e{c + 1} := (h{apply}){part}.symm.trans (t{apply}){part}")
        for i in (0, 1):
            k = f"k{2 * c + i + 1}"
            ks.append(k)
            lines.append(f"  have {k} := congrArg (fun w : {E2} => w {i}) e{c + 1}")
    lines += [f"  norm_num at {' '.join(ks)}", f"  exact ⟨{', '.join('by linarith' for _ in ks)}⟩"]
    return "\n".join(lines)


@_lean_op("midpoint_and_centroid", ("d", "d", "d"), LANE_TYPED, "ℝ ; ℝ ; ℝ ; ℝ",
          "the midpoint of AB is (A + B)/2 (`midpoint_eq_smul_add`) and the centroid of ABC is the mean of the "
          "three vertices (`Finset.centroid`, its weights 1/3), coordinate by coordinate (question words: compute "
          "the midpoint of AB and the centroid, A, B, C); refs: A, B, C")
def _midpoint_and_centroid(args, value):
    op = "midpoint_and_centroid"
    A, B, C = (_point(op, a) for a in args)
    want = [Fraction(A[0] + B[0], 2), Fraction(A[1] + B[1], 2),
            Fraction(A[0] + B[0] + C[0], 3), Fraction(A[1] + B[1] + C[1], 3)]
    _disagree(op, want, _guess(op, value, 4))
    b = NO_BINDERS.data("A B", E2).hyp(Term(f"A = {_e2(A)}", REL)).hyp(Term(f"B = {_e2(B)}", REL))
    st = _statement("value", "eqs", b,
                    ("midpoint ℝ A B = !₂[", _h(1), ", ", _h(2), f"] ∧ Finset.univ.centroid ℝ ![A, B, {_e2(C)}] = !₂[",
                     _h(3), ", ", _h(4), "]"), _one(value), "ℝ ; ℝ ; ℝ ; ℝ")
    proof = ("subst h1 h2", "refine ⟨?_, ?_⟩", "· ext i", "  fin_cases i <;> norm_num [midpoint_eq_smul_add]",
             "· ext i", f"  fin_cases i <;> {_CENTROID_SIMP}")
    return LeanBuilt(st, proof, uniqueness_proof=_coords_u(4, 2, " _ _ rfl rfl"))


@_lean_op("triangle_centroid", ("d", "d", "d"), LANE_TYPED, "ℝ ; ℝ",
          "the centroid of ABC is the mean of the three vertices (`Finset.centroid`, its weights 1/3), the point "
          "2/3 of the way from C to the midpoint of AB, coordinate by coordinate (question words: assemble the "
          "centroid from the AB midpoint and C, A, B, C); refs: A, B, C")
def _triangle_centroid(args, value):
    op = "triangle_centroid"
    A, B, C = (_point(op, a) for a in args)
    _disagree(op, [Fraction(A[0] + B[0] + C[0], 3), Fraction(A[1] + B[1] + C[1], 3)], _guess(op, value, 2))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"Finset.univ.centroid ℝ ![({_e2(A)} : {E2}), {_e2(B)}, {_e2(C)}] = !₂[", _h(1), ", ", _h(2), "]"),
                    _one(value), "ℝ ; ℝ")
    return LeanBuilt(st, ("ext i", f"fin_cases i <;> {_CENTROID_SIMP}"), uniqueness_proof=_coords_u(2, 1, ""))


# ---------------------------------------------------------------- 49.3: a center of mass on the line

@_lean_op("center_of_mass_1d", ("d", "d"), LANE_TYPED, "ℚ",
          "the center of mass of masses mᵢ at positions xᵢ on the line is Σ mᵢxᵢ / Σ mᵢ, `Finset.centerMass` "
          "(question words: compute the 1D center of mass, masses=[…], positions=[…]); refs: the masses, the "
          "positions")
def _center_of_mass_1d(args, value):
    op = "center_of_mass_1d"
    ms, xs = _ints(op, args[0], "ℕ"), _ints(op, args[1], "ℤ")
    if len(ms) != len(xs) or sum(ms) == 0:
        raise LeanOpError("op_arg_type", f"{op}: masses {ms} and positions {xs} are not one system of positive mass")
    _disagree(op, [Fraction(sum(m * x for m, x in zip(ms, xs)), sum(ms))], _guess(op, value, 1))
    n = len(ms)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"Finset.univ.centerMass ({_vector(ms)} : Fin {n} → ℚ) ({_vector(xs)} : Fin {n} → ℚ) = ", _h(1)),
                    _one(value), "ℚ")
    return LeanBuilt(st, ("norm_num [Finset.centerMass, Fin.sum_univ_succ]",))


# ---------------------------------------------------------------- 49.4: the angle of a power of the primitive root

@_lean_op("root_power_angle_deg", ("n", "n"), LANE_TYPED, "ℝ",
          "the k-th power of the primitive n-th root of unity e^{2πi/n} has the angle 2πk/n, reduced to [0, 2π) by "
          "`toIcoMod Real.two_pi_pos 0` (the 11.x `root_angle_mod_2pi` form) and written in degrees, θ · π / 180 "
          "(question words: angle (degrees) of the k-th power of the primitive root, order n, index k); refs: n, k")
def _root_power_angle_deg(args, value):
    op = "root_power_angle_deg"
    n, k = signed_ints(op, args)
    if n < 1 or k < 0:
        raise LeanOpError("op_arg_type", f"{op}: n = {n}, k = {k} is not a root order and a power")
    deg = Fraction(360 * (k % n), n)
    _disagree(op, [deg], _guess(op, value, 1))
    turns = k // n
    st = _statement("value", "eq", NO_BINDERS,
                    (f"toIcoMod Real.two_pi_pos 0 (2 * π * {k} / {n}) = ", _h(1), " * π / 180"), _one(value), "ℝ")
    proof = ("rw [toIcoMod_eq_iff]",
             f"exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, {turns}, by ring⟩")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DEGREES)


# `u` of a statement `e = ?1 * π / 180`: cancel π (π ≠ 0) from `v1 * π / 180 = θ * π / 180`
_U_DEGREES = ("  intro v1 h\n  have h2 : (v1 - ?1) * π = 0 := by linarith [h.symm.trans t]\n"
              "  rcases mul_eq_zero.1 h2 with h3 | h3\n  · linarith\n  · exact absurd h3 Real.pi_ne_zero")


# ---------------------------------------------------------------- 49.5: two homotheties at the centre 0 of the line

def _slash(op: str, num, den) -> tuple:
    p, q = signed_ints(op, [num, den])
    if q <= 0 or p == 0:
        raise LeanOpError("op_arg_type", f"{op}: the scale {p}/{q} is not a nonzero ratio")
    return Fraction(p, q), f"({_s(num)} / {_s(den)} : ℝ)"


@_lean_op("homothety_chain", ("n", "n", "n", "n", "n", "n"), LANE_TYPED, "ℝ",
          "a homothety at the centre 0 of the line with scale k sends x to k·x (`AffineMap.homothety_apply`), so "
          "the scales k₁ then k₂ send x to k₂·(k₁·x) (question words: apply the two homothety scales in sequence to "
          "x, scales p₁/q₁, p₂/q₂, x, center=0); refs: p₁, q₁, p₂, q₂, x, the centre")
def _homothety_chain(args, value):
    op = "homothety_chain"
    k1, t1 = _slash(op, args[0], args[1])
    k2, t2 = _slash(op, args[2], args[3])
    x, c = signed_ints(op, args[4:6])
    if c != 0:
        raise LeanOpError("op_arg_type", f"{op}: the centre {c} is not 0")
    _disagree(op, [k2 * k1 * x], _guess(op, value, 1))
    hom = "AffineMap.homothety (0 : ℝ)"
    st = _statement("value", "eq", NO_BINDERS, (f"{hom} {t2} ({hom} {t1} {_zarg(x)}) = ", _h(1)), _one(value), "ℝ")
    proof = ("simp only [AffineMap.homothety_apply, vsub_eq_sub, vadd_eq_add, smul_eq_mul]", "norm_num")
    return LeanBuilt(st, proof)
