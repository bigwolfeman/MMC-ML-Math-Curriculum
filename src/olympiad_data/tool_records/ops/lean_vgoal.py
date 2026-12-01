"""Lean ops of the verified-goal leaf stages 58-62 (Spec 03, W-VG58).

Bands 58-62 are the `verified_goal` leaf stages (`generators/verified_goal.py`): one to three certified leaves (a
determinant, a gap, a Catalan number, a CRT class) under one short question, "{verb} the {task} {prep} {data}.". The
data are prose (`A=(-3,0)`, `x=37, y=42`, `f={0:4,1:5}`, `x≡27 (mod 31)`) with no `$...$` span, so the ops read
question numbers (`nN`), structures (`dN`) and, for a value head the text ends (`x0=5`), prose expressions (`eN`).
Each op checks every number its statement assumes (`op_arg_type`), computes the answer from the question and
refuses a guess that names another value (`value_disagrees`) or another outcome (`verdict_disagrees`), so a false
statement never reaches the kernel.

| op | stage | statement |
|---|---|---|
| `collinearity_det` | 58.1 | `(!![x₁, y₁, 1; x₂, y₂, 1; x₃, y₃, 1] : Matrix (Fin 3) (Fin 3) ℤ).det = ?1` (the `matrix_det` form) |
| `difference_inner_product` | 58.2.4 | `(P − R) ⬝ᵥ (Q − R) = ?1` over `Fin 2 → ℤ`, R a binder (it is used twice) |
| `circle_point_power` | 58.3 | `EuclideanGeometry.Sphere.power ⟨O, r⟩ P = ?1` |
| `midpoint_distance_sq` | 58.5 | `dist O (midpoint ℝ A B) ^ 2 = ?1` |
| `scaled_difference` | 59.1 | `m * (b - a) = ?1` over ℤ |
| `cauchy_schwarz_gap` | 59.2.2 | `(a * d - b * c) ^ 2 = ?1` for u = (a, b), v = (c, d) |
| `discriminant_value` | 59.2.4 | `b ^ 2 - 4 * a * c = ?1` at the stated a, b, c |
| `value_list_sum` | 59.3, 59.7 | `([…] : List ℕ).sum = ?1` |
| `amgm_gap_multiple` | 59.5 | `k * ((x + y) ^ 2 - 4 * x * y) = ?1` (the `sum_square_amgm_gap` form, scaled) |
| `table_double_apply` | 60.3 | `(f (f x₀)).val = ?1` for the stated table f on `Fin n` |
| `regular_graph_edges_or_none` | 61.2.1 | the statements of 15.16 `regular_graph_or_infeasible`, its label named `none` |
| `complete_bipartite_edges` | 61.2.2 | `(completeBipartiteGraph (Fin l) (Fin r)).edgeSet.encard = ?1` |
| `catalan_number` | 61.5 | `catalan n = ?1` |
| `catalan_mod` | 61.6 | `catalan n % m = ?1` |
| `catalan_of_mod` | 62.2.3 | `catalan (a % m) = ?1` |
| `linear_root_square` | 62.1 | `x ^ 2 = ?1` for every x with k * x = c |
| `mod_square` | 62.2.2 | `(a % m) ^ 2 = ?1` |
| `sum_mod` | 62.5 | `(a + b) % m = ?1` |
| `integer_interval_min` | 59.4 | `IsLeast (f '' Set.Icc lo hi) ?1` for f : ℤ → ℤ with `∀ x : ℤ, f x = x ^ 2 + p * x + q` (W-GFIX58) |
| `shifted_odd_sum` | 60.2.2 | `f (-k) + f 0 = ?1` for every f : ℚ → ℚ with `Function.Odd (fun x : ℚ => f x - c)` and f k = v (W-GFIX58) |
| `affine_two_points` | 60.4 | `a = ?1 ∧ b = ?2` for every a, b : ℚ with a·x₀ + b = y₀ and a·x₁ + b = y₁ (W-GFIX58) |
| `degree_sequence_edges_or_none` | 61.2.4 | `∃ G : SimpleGraph (Fin n), …, (∀ i, G.degree i = d i) ∧ G.edgeFinset.card = ?1`, or `¬ ∃ G …` (W-GFIX58) |
| `parity_class_sizes` | 61.3 | `((Finset.Icc 0 (n - 1)).filter Even).card = ?1 ∧ ((Finset.Icc 0 (n - 1)).filter Odd).card = ?2` (W-GFIX58) |
| `least_crt_square`, `least_crt_multiple` | 62.2.1, 62.2.4 | `∃ x : ℕ, IsLeast {x : ℕ \| x % m₁ = r₁ ∧ x % m₂ = r₂} x ∧ x ^ 2 = ?1` (`k * x`) (W-GFIX58) |

Reused, not redefined (STYLE §5.6, one op per concept): 58.4 `pt_midpoint` and 62.3 `pt_distance`
(`lean_geometry.py`), 59.2.1 and 59.2.3 `sum_square_amgm_gap` (`lean_closure_a.py`), 61.1 `derangement_count` and
61.2.3 `tree_edge_count` (`lean_counting.py`), and the builder of 15.16 `regular_graph_or_infeasible`
(`lean_counting.py`) under `regular_graph_edges_or_none`, which adds the value check that op does not make.
`derangement_count` and `tree_edge_count` do not refuse a wrong guess themselves: the kernel refuses it (`t` and `u`
fail). The shared checks (`_disagree`, `_guess`, `_expect`, `_ints`, `_arg`, `_catalan`) are `lean_closure_a`'s.
"""
from __future__ import annotations

import dataclasses
from fractions import Fraction

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import transcribe as T
from olympiad_data.tool_records.ops.lean import (
    BINDER,
    LANE_TYPED,
    NO_BINDERS,
    REL,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _h,
    _Hole,
    _lean_op,
    _one,
    _statement,
    span_term,
    verdict,
)
from olympiad_data.tool_records.ops.lean_calculus import _prose
from olympiad_data.tool_records.ops.lean_closure_read import _coefficients, _fraction
from olympiad_data.tool_records.ops.lean_closure_a import (
    _U_EQ,
    _arg,
    _catalan,
    _disagree,
    _expect,
    _guess,
    _ints,
    _lit,
)
from olympiad_data.tool_records.ops.lean_counting import _regular_graph_or_infeasible
from olympiad_data.tool_records.ops.lean_proof import (
    E2,
    _pt,
    check_decided,
    refuse_holes,
    signed_ints,
    verdict_op,
)

_U_BOUND = "  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)"


# ---------------------------------------------------------------- shared checks

def _point(op: str, atom) -> tuple:
    """A point `(x,y)` the question writes (`dN`), as two integers."""
    xs = _ints(op, atom, "ℤ")
    if len(xs) != 2:
        raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r} is not a point (x,y)")
    return xs[0], xs[1]


def _nonneg(op: str, values: list) -> None:
    if any(v < 0 for v in values):
        raise LeanOpError("op_arg_type", f"{op}: {values} must be natural numbers")


def _value(op: str, want, value, hole_type: str, lhs: str, proof: tuple, binders=NO_BINDERS,
           u: str | None = _U_EQ) -> LeanBuilt:
    """`theorem t <binders> : <lhs> = ?1`, written only after the guess is checked against the computed value."""
    _disagree(op, [Fraction(want)], _guess(op, value, 1))
    st = _statement("value", "eq", binders, (lhs, _h(1)), _one(value), hole_type)
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 58.1: the collinearity determinant

@_lean_op("collinearity_det", ("d", "d", "d"), LANE_TYPED, "ℤ",
          "three points are collinear exactly when the determinant with rows (x, y, 1) is 0; the determinant is "
          "`Matrix.det` of the 3x3 integer matrix (the `matrix_det` form), decided by the kernel (question words: "
          "the collinearity determinant of (A,B,C)); refs: A, B, C")
def _collinearity_det(args, value):
    op = "collinearity_det"
    (ax, ay), (bx, by), (cx, cy) = (_point(op, a) for a in args)
    det = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    rows = "; ".join(f"{x}, {y}, 1" for x, y in ((ax, ay), (bx, by), (cx, cy)))
    return _value(op, det, value, "ℤ", f"(!![{rows}] : Matrix (Fin 3) (Fin 3) ℤ).det = ", ("decide +kernel",))


# ---------------------------------------------------------------- 58.2.4: the inner product of two differences

@_lean_op("difference_inner_product", ("d", "d", "d"), LANE_TYPED, "ℤ",
          "the inner product of P − R and Q − R as the dot product `⬝ᵥ` of integer vectors `Fin 2 → ℤ`; R is used "
          "twice, so it is a binder with its defining equation (STYLE §5.2), decided by the kernel (question words: "
          "the inner product of (P-R) and (Q-R)); refs: P, Q, R")
def _difference_inner_product(args, value):
    op = "difference_inner_product"
    (px, py), (qx, qy), (rx, ry) = (_point(op, a) for a in args)
    dot = (px - rx) * (qx - rx) + (py - ry) * (qy - ry)
    b = NO_BINDERS.data("R", "Fin 2 → ℤ").hyp(Term(f"R = ![{rx}, {ry}]", REL))
    return _value(op, dot, value, "ℤ", f"(![{px}, {py}] - R) ⬝ᵥ (![{qx}, {qy}] - R) = ",
                  ("subst h1", "decide +kernel"), b, _U_BOUND)


# ---------------------------------------------------------------- 58.3: the power of a point

@_lean_op("circle_point_power", ("d", "d", "n"), LANE_TYPED, "ℝ",
          "the power of P with respect to the circle with centre O and radius r is |OP|² − r², Mathlib's "
          "`EuclideanGeometry.Sphere.power`; the circle is used once, so it is written in place as `⟨O, r⟩` "
          "(question words: the power of P w.r.t. the circle (O,r)); refs: O, P, r")
def _circle_point_power(args, value):
    op = "circle_point_power"
    (ox, oy), (px, py) = _point(op, args[0]), _point(op, args[1])
    (r,) = signed_ints(op, args[2:])
    if r <= 0:
        raise LeanOpError("op_arg_type", f"{op}: the radius {r} is not positive")
    power = (px - ox) ** 2 + (py - oy) ** 2 - r * r
    lhs = f"EuclideanGeometry.Sphere.power ⟨{_pt(str(ox), str(oy))}, {r}⟩ ({_pt(str(px), str(py))} : {E2}) = "
    proof = ("rw [EuclideanGeometry.Sphere.power, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]",
             "norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]")
    return _value(op, power, value, "ℝ", lhs, proof)


# ---------------------------------------------------------------- 58.5: |OM|² for the midpoint M of AB

@_lean_op("midpoint_distance_sq", ("n", "d", "d", "d"), LANE_TYPED, "ℝ",
          "the squared distance from O to the midpoint M of AB: M is `midpoint ℝ A B`, written in place (used once), "
          "and `EuclideanSpace.dist_eq` with `Real.sq_sqrt` give the sum of squares (question words: |OM|^2 where M "
          "is the midpoint of AB); refs: the 2 of |OM|^2, A, B, O")
def _midpoint_distance_sq(args, value):
    op = "midpoint_distance_sq"
    (two,) = signed_ints(op, args[:1])
    _expect(op, [two], [2], "the 2 of |OM|^2")
    (ax, ay), (bx, by), (ox, oy) = (_point(op, a) for a in args[1:])
    want = (Fraction(ax + bx, 2) - ox) ** 2 + (Fraction(ay + by, 2) - oy) ** 2
    lhs = f"dist ({_pt(str(ox), str(oy))} : {E2}) (midpoint ℝ {_pt(str(ax), str(ay))} {_pt(str(bx), str(by))}) ^ 2 = "
    proof = ("rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]",
             "norm_num [Fin.sum_univ_two, midpoint_eq_smul_add, Real.dist_eq, sq_abs]")
    return _value(op, want, value, "ℝ", lhs, proof)


# ---------------------------------------------------------------- 59.1, 59.2.2, 59.2.4, 59.5: formulas at stated numbers

@_lean_op("scaled_difference", ("n", "n", "n"), LANE_TYPED, "ℤ",
          "the product m·(b − a) at the stated a, b, m, decided by the kernel (question words: the m*(b-a) "
          "sign-legality product); refs: a, b, m")
def _scaled_difference(args, value):
    op = "scaled_difference"
    a, b, m = signed_ints(op, args)
    return _value(op, m * (b - a), value, "ℤ", f"({m} : ℤ) * ({b} - {_arg(a)}) = ", ("decide +kernel",))


@_lean_op("cauchy_schwarz_gap", ("n", "d", "d"), LANE_TYPED, "ℤ",
          "the Cauchy-Schwarz gap (a² + b²)(c² + d²) − (ac + bd)² of u = (a, b) and v = (c, d), in the closed form "
          "(ad − bc)² the question writes, decided by the kernel (question words: the Cauchy-Schwarz gap (ad-bc)^2, "
          "u=(a,b), v=(c,d)); refs: the 2 of (ad-bc)^2, u, v")
def _cauchy_schwarz_gap(args, value):
    op = "cauchy_schwarz_gap"
    (two,) = signed_ints(op, args[:1])
    _expect(op, [two], [2], "the 2 of (ad-bc)^2")
    (a, b), (c, d) = _point(op, args[1]), _point(op, args[2])
    return _value(op, (a * d - b * c) ** 2, value, "ℤ", f"(({a} : ℤ) * {_arg(d)} - {_arg(b)} * {_arg(c)}) ^ 2 = ",
                  ("decide +kernel",))


@_lean_op("discriminant_value", ("n", "n", "n", "n", "n"), LANE_TYPED, "ℤ",
          "the discriminant b² − 4ac of a x² + b x + c at the stated a, b, c, in the form the question writes, "
          "decided by the kernel (question words: the discriminant b^2-4ac); refs: the 2 and the 4 of b^2-4ac, a, b, c")
def _discriminant_value(args, value):
    op = "discriminant_value"
    two, four, a, b, c = signed_ints(op, args)
    _expect(op, [two, four], [2, 4], "the 2 and the 4 of b^2-4ac")
    return _value(op, b * b - 4 * a * c, value, "ℤ", f"({b} : ℤ) ^ 2 - 4 * {_arg(a)} * {_arg(c)} = ",
                  ("decide +kernel",))


@_lean_op("amgm_gap_multiple", ("n", "n", "n"), LANE_TYPED, "ℤ",
          "k times the AM-GM gap (x + y)² − 4xy, in the `sum_square_amgm_gap` form, decided by the kernel (question "
          "words: the k times the AM-GM gap, x=…, y=…, k=…); refs: x, y, k")
def _amgm_gap_multiple(args, value):
    op = "amgm_gap_multiple"
    x, y, k = signed_ints(op, args)
    return _value(op, k * ((x + y) ** 2 - 4 * x * y), value, "ℤ",
                  f"({k} : ℤ) * (({x} + {_arg(y)}) ^ 2 - 4 * {_arg(x)} * {_arg(y)}) = ", ("decide +kernel",))


# ---------------------------------------------------------------- 59.3, 59.7: the sum of a list

@_lean_op("value_list_sum", ("d",), LANE_TYPED, "ℕ",
          "the sum of a list of natural numbers the question writes, `List.sum`, decided by the kernel (question "
          "words: the sum of the value list, values=[…]); ref: the list")
def _value_list_sum(args, value):
    op = "value_list_sum"
    vals = _ints(op, args[0], "ℕ")
    listed = ", ".join(str(v) for v in vals)
    return _value(op, sum(vals), value, "ℕ", f"([{listed}] : List ℕ).sum = ", ("decide +kernel",))


# ---------------------------------------------------------------- 60.3: f(f(x₀)) on a finite table

def _map_pairs(op: str, atom) -> list:
    """The (key, value) integer pairs of a question map `{k:v,…}` (`dN`), in question order."""
    if not isinstance(atom, T.StructureAtom):
        raise LeanOpError("op_arg_type", f"{op}: {getattr(atom, 'ref', atom)!r} is not a structure (`dN`)")
    node = atom.node
    if node[0] != "group" or node[1] != "{" or not node[2] or not node[3]:
        raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r} is not a map {{k:v,…}}")
    out = []
    for item in node[3]:
        if not (isinstance(item, tuple) and len(item) == 2 and all(x[:2] == ("atom", "number") for x in item)):
            raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r}: entry {item!r} is not k:v of numbers")
        try:
            out.append(tuple(int(x[2].replace("−", "-")) for x in item))
        except ValueError:
            raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r}: entry {item!r} is not integers") from None
    return out


@_lean_op("table_double_apply", ("d", "e"), LANE_TYPED, "ℕ",
          "a table f on {0..n−1} is the function `Fin n → Fin n` it lists; f is used twice, so it is a binder with "
          "its defining equation, and f(f(x₀)) is decided by the kernel, its value read by `.val` (question words: "
          "f(f(x0)) on the finite table, f={0:…}, x0=…); refs: the table, the prose value x0")
def _table_double_apply(args, value):
    op = "table_double_apply"
    pairs = _map_pairs(op, args[0])
    x0_atom = _prose(op, args[1], "value", "x0")
    try:
        x0 = int(x0_atom.value)
    except (TypeError, ValueError):
        raise LeanOpError("op_arg_type", f"{op}: x0 = {x0_atom.text!r} is not an integer") from None
    n = len(pairs)
    if [k for k, _ in pairs] != list(range(n)) or any(not 0 <= v < n for _, v in pairs) or not 0 <= x0 < n:
        raise LeanOpError("op_arg_type", f"{op}: {pairs} at x0 = {x0} is not a table on {{0..{n - 1}}} in key order")
    f = [v for _, v in pairs]
    b = NO_BINDERS.data("f", f"Fin {n} → Fin {n}").hyp(Term(f"f = ![{', '.join(str(v) for v in f)}]", REL))
    return _value(op, f[f[x0]], value, "ℕ", f"(f (f {x0})).val = ", ("subst h1", "decide +kernel"), b, _U_BOUND)


# ---------------------------------------------------------------- 61.2.1: a regular graph's edges, or none

_NONE = "none"
_INFEASIBLE = "infeasible"  # the label of 15.16 `regular_graph_or_infeasible`, whose statements this op states


@verdict_op("regular_graph_edges_or_none", ("n", "n"), (LS.VALUE_OUTCOME, _NONE),
            "a k-regular simple graph on V vertices (k < V) exists exactly when V·k is even, with V·k/2 edges "
            "(the circulant graph, handshake); odd V·k has none: the statements of 15.16 "
            "`regular_graph_or_infeasible`, whose label is `infeasible`, under the stage's label `none`, and the "
            "valued outcome checked against V·k/2 (question words: the edge count of a k-regular graph on V "
            "vertices, V=…, k=…); refs: V, k", hole_type="ℕ")
def _regular_graph_edges_or_none(args, outcome, value):
    op = "regular_graph_edges_or_none"
    n, d = signed_ints(op, args)
    _nonneg(op, [n, d])
    decided = None if d >= n else (LS.VALUE_OUTCOME if n * d % 2 == 0 else _NONE)
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _NONE), f"V·k = {n * d}, k {'<' if d < n else '≥'} V")
    if outcome == LS.VALUE_OUTCOME:
        _disagree(op, [Fraction(n * d // 2)], _guess(op, value, 1))
    built = _regular_graph_or_infeasible(args, _INFEASIBLE if outcome == _NONE else outcome, value)

    def named(pairs):
        return tuple((_NONE if label == _INFEASIBLE else label, rest) for label, rest in pairs)

    return dataclasses.replace(built, others=named(built.others), refutes=named(built.refutes))


# ---------------------------------------------------------------- 61.2.2: the edges of K_{l,r}

@_lean_op("complete_bipartite_edges", ("n", "n"), LANE_TYPED, "ℕ∞",
          "the complete bipartite graph on parts of l and r vertices has l·r edges "
          "(`SimpleGraph.encard_edgeSet_completeBipartiteGraph`), the most edges of any bipartite graph on those "
          "parts (question words: the maximum edges of a complete bipartite graph, left=l, right=r); refs: l, r")
def _complete_bipartite_edges(args, value):
    op = "complete_bipartite_edges"
    left, right = signed_ints(op, args)
    if left < 1 or right < 1:
        raise LeanOpError("op_arg_type", f"{op}: the parts {left} and {right} must be positive")
    proof = ("rw [SimpleGraph.encard_edgeSet_completeBipartiteGraph]",
             "simp only [ENat.card_eq_coe_fintype_card, Fintype.card_fin]", "rfl")
    return _value(op, left * right, value, "ℕ∞",
                  f"(completeBipartiteGraph (Fin {left}) (Fin {right})).edgeSet.encard = ", proof)


# ---------------------------------------------------------------- 61.5, 61.6, 62.2.3: Catalan numbers

_CATALAN = ("rw [catalan_eq_centralBinom_div, Nat.centralBinom_eq_two_mul_choose]",
            "norm_num [Nat.choose_eq_factorial_div_factorial, Nat.factorial]")
_CATALAN_MAX = 20  # norm_num unfolds (2n)! once; measured up to n = 18 (the largest n the bands draw; 3.8 s), 20 is the cap


def _catalan_index(op: str, n: int) -> None:
    if not 0 <= n <= _CATALAN_MAX:
        raise LeanOpError("op_arg_type", f"{op}: n = {n} is outside 0..{_CATALAN_MAX}")


@_lean_op("catalan_number", ("n",), LANE_TYPED, "ℕ",
          "Mathlib's `catalan n`, evaluated through `catalan_eq_centralBinom_div` and the factorial form of the "
          "central binomial (question words: the n-th Catalan number, n=…); ref: n")
def _catalan_number(args, value):
    op = "catalan_number"
    (n,) = signed_ints(op, args)
    _catalan_index(op, n)
    return _value(op, _catalan(n), value, "ℕ", f"catalan {n} = ", _CATALAN)


@_lean_op("catalan_mod", ("n", "n"), LANE_TYPED, "ℕ",
          "`catalan n % m`, the Catalan number evaluated as `catalan_number` and reduced (question words: the n-th "
          "Catalan number reduced mod m, the n-th Catalan number mod m, n=…, m=…); refs: n, m")
def _catalan_mod(args, value):
    op = "catalan_mod"
    n, m = signed_ints(op, args)
    _catalan_index(op, n)
    if m < 1:
        raise LeanOpError("op_arg_type", f"{op}: the modulus {m} is not positive")
    return _value(op, _catalan(n) % m, value, "ℕ", f"catalan {n} % {m} = ", _CATALAN)


@_lean_op("catalan_of_mod", ("n", "n"), LANE_TYPED, "ℕ",
          "`catalan (a % m)`: the index reduced, then the Catalan number evaluated as `catalan_number` (question "
          "words: the (a mod m)-th Catalan number, a=…, m=…); refs: a, m")
def _catalan_of_mod(args, value):
    op = "catalan_of_mod"
    a, m = signed_ints(op, args)
    if a < 0 or m < 1:
        raise LeanOpError("op_arg_type", f"{op}: a = {a} must be natural and m = {m} positive")
    _catalan_index(op, a % m)
    return _value(op, _catalan(a % m), value, "ℕ", f"catalan ({a} % {m}) = ", _CATALAN)


# ---------------------------------------------------------------- 62.1: the square of the root of kx = c

@_lean_op("linear_root_square", ("n", "n"), LANE_TYPED, "ℚ",
          "every x with k·x = c is c/k, so x² is (c/k)²: `linarith` solves the equation, `u` takes x = c/k (question "
          "words: the square of the root of kx=c, given kx=c with numbers); refs: k, c")
def _linear_root_square(args, value):
    op = "linear_root_square"
    k, c = signed_ints(op, args)
    if k == 0:
        raise LeanOpError("op_arg_type", f"{op}: k = 0 has no single root")
    root = Fraction(c, k)
    lit = str(root) if root.denominator == 1 else f"{root.numerator} / {root.denominator}"
    lit = f"({lit})" if root < 0 or root.denominator != 1 else lit
    b = NO_BINDERS.data("x", "ℚ").hyp(Term(f"{k} * x = {c}", REL))
    proof = (f"have h2 : x = {lit} := by linarith", "subst h2", "norm_num")
    u = f"  intro v1 h\n  exact (h {lit} (by norm_num)).symm.trans (t {lit} (by norm_num))"
    return _value(op, root * root, value, "ℚ", "x ^ 2 = ", proof, b, u)


# ---------------------------------------------------------------- 62.2.2, 62.5: residues

@_lean_op("mod_square", ("n", "n"), LANE_TYPED, "ℕ",
          "the residue a mod m, squared, decided by the kernel (question words: the square of a mod m, a=…, m=…); "
          "refs: a, m")
def _mod_square(args, value):
    op = "mod_square"
    a, m = signed_ints(op, args)
    if a < 0 or m < 1:
        raise LeanOpError("op_arg_type", f"{op}: a = {a} must be natural and m = {m} positive")
    return _value(op, (a % m) ** 2, value, "ℕ", f"({a} % {m}) ^ 2 = ", ("decide +kernel",))


@_lean_op("sum_mod", ("n", "n", "n"), LANE_TYPED, "ℕ",
          "the residue of a + b mod m, decided by the kernel (question words: the (a+b) mod m, a=…, b=…, m=…); "
          "refs: a, b, m")
def _sum_mod(args, value):
    op = "sum_mod"
    a, b, m = signed_ints(op, args)
    if a < 0 or b < 0 or m < 1:
        raise LeanOpError("op_arg_type", f"{op}: a = {a}, b = {b} must be natural and m = {m} positive")
    return _value(op, (a + b) % m, value, "ℕ", f"({a} + {b}) % {m} = ", ("decide +kernel",))


# ---------------------------------------------------------------- W-GFIX58 (2026-11-06): the lanes of the fixed generators
#
# The 2026-11-06 none plan (c) fixed nine generators of these bands (copies, objects that do not exist, unstated
# rules). Seven of their lanes are honest now and get an op here; 61.4 (Burnside) and 60.2.1 (the band-60 `mod`
# reader gap) stay `none` (family file §4).

# ---------------------------------------------------------------- 59.4: the integer minimum of x² + p x + q on [lo, hi]

@_lean_op("integer_interval_min", ("e",), LANE_TYPED, "ℤ",
          "the least value of a monic quadratic over the integers of [lo, hi]: `IsLeast` of the image of "
          "`Set.Icc lo hi` under the bound f : ℤ → ℤ, the clamped vertex as the witness, every other integer of the "
          "interval checked by `interval_cases` (question words: the integer minimum, f(x)=x^2+px+q on [lo,hi]); "
          "ref: the prose function head with its domain (W-READ2)")
def _integer_interval_min(args, value):
    op = "integer_interval_min"
    f = _prose(op, args[0], "function")
    if len(f.domain) != 2:
        raise LeanOpError("op_arg_type", f"{op}: {f.ref} states no domain `on [lo,hi]`")
    one, p, q = _coefficients(op, f, 2)
    lo, hi = (_fraction(d) for d in f.domain)
    if one != 1 or any(v.denominator != 1 for v in (p, q, lo, hi)) or p.numerator % 2 or not lo < hi:
        raise LeanOpError("op_arg_type", f"{op}: {f.text!r} on [{lo}, {hi}] is not a monic integer quadratic with "
                                         "an integer vertex on an integer interval")
    p, q, lo, hi = (int(v) for v in (p, q, lo, hi))
    xstar = min(max(-p // 2, lo), hi)
    _disagree(op, [Fraction(xstar * xstar + p * xstar + q)], _guess(op, value, 1))
    x, fn, body = f.variable, f.name, span_term(f).text
    ends = [span_term(d).arg() for d in f.domain]
    binders = NO_BINDERS.data(fn, "ℤ → ℤ").hyp(Term(f"∀ {x} : ℤ, {fn} {x} = {body}", BINDER))
    st = _statement("value", "IsLeast", binders,
                    (f"IsLeast ({fn} '' Set.Icc {ends[0]} {ends[1]}) ", _Hole(1, True)), _one(value), "ℤ")
    proof = (f"refine ⟨⟨{xstar}, by norm_num, by rw [h1]; norm_num⟩, ?_⟩", f"rintro _ ⟨{x}, ⟨h2, h3⟩, rfl⟩",
             "rw [h1]", f"interval_cases {x} <;> norm_num")
    fun = f"(fun {x} : ℤ => {body})"  # given, not unified (as `quadratic_function_min`)
    u = f"  intro v1 h\n  exact (h {fun} fun {x} => rfl).unique (t {fun} fun {x} => rfl)"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 60.2.2: f(-k) + f(0) when f - c is odd

@_lean_op("shifted_odd_sum", ("n", "n", "n", "n"), LANE_TYPED, "ℚ",
          "g = f − c odd gives g(0) = 0, so f(0) = c, and g(−k) = −g(k), so f(−k) = 2c − f(k): `Function.Odd` of "
          "`fun x => f x - c` at 0 and at k, then `linarith`; `u` takes the line f(x) = c + (v − c)/k · x "
          "(question words: f(-k)+f(0) where f(x)-c is odd, c=…, k=…, f(k)=…); refs: the 0 of f(0), c, k, f(k)")
def _shifted_odd_sum(args, value):
    op = "shifted_odd_sum"
    zero, c, k, v = signed_ints(op, args)
    _expect(op, [zero], [0], "the 0 of f(0)")
    if c == 0 or k < 1:
        raise LeanOpError("op_arg_type", f"{op}: c = {c} must be nonzero and k = {k} positive")
    _disagree(op, [Fraction(3 * c - v)], _guess(op, value, 1))
    shifted = f"f x - {c}" if c > 0 else f"f x + {-c}"
    b = (NO_BINDERS.data("f", "ℚ → ℚ").hyp(Term(f"Function.Odd (fun x : ℚ => {shifted})", REL))
         .hyp(Term(f"f {k} = {v}", REL)))
    st = _statement("value", "eq", b, (f"f (-{k}) + f 0 = ", _h(1)), _one(value), "ℚ")
    proof = ("have h3 := h1 0", f"have h4 := h1 {k}", "simp only [neg_zero] at h3 h4", "linarith")
    slope = _lit(Fraction(v - c, k))
    u = (f"  intro v1 h\n  have h5 := h (fun x : ℚ => {c} + {slope} * x) (fun a => by ring) (by norm_num)\n"
         "  norm_num at h5\n  linarith")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 60.4: f(x) = a x + b through two points

@_lean_op("affine_two_points", ("n", "n", "n", "n"), LANE_TYPED, "ℚ ; ℚ",
          "two values of f(x) = a x + b fix a and b: the two linear equations in a, b, solved by `linarith` (question "
          "words: the a,b for f(x)=ax+b, f(x₀)=y₀, f(x₁)=y₁); refs: x₀, y₀, x₁, y₁")
def _affine_two_points(args, value):
    op = "affine_two_points"
    x0, y0, x1, y1 = signed_ints(op, args)
    if x0 == x1:
        raise LeanOpError("op_arg_type", f"{op}: x₀ = x₁ = {x0} fixes no slope")
    a = Fraction(y1 - y0, x1 - x0)
    b = y0 - a * x0
    _disagree(op, [a, b], _guess(op, value, 2))
    binders = (NO_BINDERS.data("a b", "ℚ").hyp(Term(f"{x0} * a + b = {y0}", REL))
               .hyp(Term(f"{x1} * a + b = {y1}", REL)))
    st = _statement("value", "eq", binders, ("a = ", _h(1), " ∧ b = ", _h(2)), _one(value), "ℚ ; ℚ")
    u = (f"  intro v1 v2 h\n  have h3 := h ({_lit(a)}) ({_lit(b)}) (by norm_num) (by norm_num)\n"
         "  exact ⟨h3.1.symm, h3.2.symm⟩")
    return LeanBuilt(st, ("constructor <;> linarith",), uniqueness_proof=u)


# ---------------------------------------------------------------- 61.2.4: the edges of a graph with a degree sequence

def _havel_hakimi(deg: list) -> list | None:
    """The edges (i, j), i < j, of a simple graph on range(len(deg)) whose vertex i has degree deg[i], or None when
    no simple graph has those degrees: Havel-Hakimi, joining the vertex of largest remaining degree to the next
    largest ones (ties to the lower index)."""
    need = list(deg)
    edges = []
    while True:
        order = sorted(range(len(need)), key=lambda i: (-need[i], i))
        head = order[0]
        if need[head] == 0:
            return sorted(edges)
        rest = order[1:need[head] + 1]
        if len(rest) < need[head] or any(need[j] == 0 for j in rest):
            return None
        for j in rest:
            need[j] -= 1
            edges.append((min(head, j), max(head, j)))
        need[head] = 0


_DEG_SUM = "simp only [{h}, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ] at {s}"


@verdict_op("degree_sequence_edges_or_none", ("d",), (LS.VALUE_OUTCOME, _NONE),
            "a degree sequence with an odd sum belongs to no graph (handshake: the degrees sum to twice the edges); "
            "a graphical one belongs to the graph Havel-Hakimi builds, written as `SimpleGraph.fromRel` of its edge "
            "list, its degrees and edge count decided by the kernel (question words: the edge count from the degree "
            "sequence, deg=[…]); ref: the degree list", hole_type="ℕ")
def _degree_sequence_edges_or_none(args, outcome, value):
    op = "degree_sequence_edges_or_none"
    deg = _ints(op, args[0], "ℕ")
    n = len(deg)
    edges = _havel_hakimi(deg) if sum(deg) % 2 == 0 else None
    if sum(deg) % 2 == 0 and edges is None:
        raise LeanOpError("op_arg_type", f"{op}: {deg} has an even sum but no simple graph has these degrees")
    decided = _NONE if edges is None else LS.VALUE_OUTCOME
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _NONE), f"the degree sum is {sum(deg)}")
    vec = "![" + ", ".join(str(d) for d in deg) + "]"
    degrees = f"∀ i : Fin {n}, G.degree i = {vec} i"
    graph = f"∃ (G : SimpleGraph (Fin {n})) (_ : DecidableRel G.Adj), "
    handshake = ("have h2 := G.sum_degrees_eq_twice_card_edges", _DEG_SUM.format(h="h1", s="h2"), "omega")
    infeasible = verdict(Term(graph + degrees, BINDER), False)
    holes = [Lit("v1")] if outcome == _NONE else value
    valued = _statement("value", "exists", NO_BINDERS, (graph + f"({degrees}) ∧ G.edgeFinset.card = ", _h(1)),
                        holes, "ℕ")
    if outcome == _NONE:
        refuse_holes(op, value)
        return LeanBuilt(infeasible, ("rintro ⟨G, _, h1⟩",) + handshake, others=((LS.VALUE_OUTCOME, valued),),
                         refutes=((LS.VALUE_OUTCOME, ("rintro ⟨v1, G, _, h1, -⟩",) + handshake),))
    _disagree(op, [Fraction(len(edges))], _guess(op, value, 1))
    pairs = ", ".join(f"({i}, {j})" for i, j in edges) if edges else ""
    rel = f"[{pairs}]" if edges else "([] : List (ℕ × ℕ))"
    g = f"SimpleGraph.fromRel (fun i j : Fin {n} => (i.val, j.val) ∈ {rel})"
    u = ("  intro v1 h\n  obtain ⟨G, _, hdeg, hcard⟩ := h\n  have h1 := G.sum_degrees_eq_twice_card_edges\n  "
         + _DEG_SUM.format(h="hdeg", s="h1") + "\n  omega")
    return LeanBuilt(valued, (f"refine ⟨{g}, inferInstance, by decide +kernel, by decide +kernel⟩",),
                     uniqueness_proof=u, others=((_NONE, infeasible),),
                     refutes=((_NONE, (f"exact fun h => h ⟨{g}, inferInstance, by decide +kernel⟩",)),))


# ---------------------------------------------------------------- 61.3: the even and odd classes of {0, …, n−1}

@_lean_op("parity_class_sizes", ("n", "n", "n"), LANE_TYPED, "ℕ ; ℕ",
          "the even and odd members of `Finset.Icc 0 (n - 1)` = {0, …, n−1}, counted by the kernel (question words: the "
          "sizes of the even/odd color classes of {0,...,n-1}, n=…); refs: the 0 and the 1 of {0,...,n-1}, n")
def _parity_class_sizes(args, value):
    op = "parity_class_sizes"
    zero, one, n = signed_ints(op, args)
    _expect(op, [zero, one], [0, 1], "the 0 and the 1 of {0,...,n-1}")
    if n < 1:
        raise LeanOpError("op_arg_type", f"{op}: n = {n} must be positive")
    _disagree(op, [Fraction((n + 1) // 2), Fraction(n // 2)], _guess(op, value, 2))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"((Finset.Icc {zero} ({n} - {one})).filter Even).card = ", _h(1),
                     f" ∧ ((Finset.Icc {zero} ({n} - {one})).filter Odd).card = ", _h(2)), _one(value), "ℕ ; ℕ")
    return LeanBuilt(st, ("decide +kernel",),
                     uniqueness_proof="  intro v1 v2 h\n  exact ⟨h.1.symm.trans t.1, h.2.symm.trans t.2⟩")


# ---------------------------------------------------------------- 62.2.1, 62.2.4: the least member of a CRT class

def _least_crt(op: str, r1: int, m1: int, r2: int, m2: int) -> int:
    if min(m1, m2) < 1 or not (0 <= r1 < m1 and 0 <= r2 < m2):
        raise LeanOpError("op_arg_type", f"{op}: x ≡ {r1} (mod {m1}), x ≡ {r2} (mod {m2}) needs residues below "
                                         "their positive moduli")
    for x in range(m1 * m2):
        if x % m1 == r1 and x % m2 == r2:
            return x
    raise LeanOpError("op_arg_type", f"{op}: the system has no solution; the statement asserts a least element")


def _least_crt_value(op: str, r1, m1, r2, m2, tail: str, want: int, value) -> LeanBuilt:
    x = _least_crt(op, r1, m1, r2, m2)
    _disagree(op, [Fraction(want)], _guess(op, value, 1))
    st = _statement("value", "exists", NO_BINDERS,
                    (f"∃ x : ℕ, IsLeast {{x : ℕ | x % {m1} = {r1} ∧ x % {m2} = {r2}}} x ∧ {tail} = ", _h(1)),
                    _one(value), "ℕ")
    proof = (f"exact ⟨{x}, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, "
             "by decide +kernel⟩",)
    u = ("  intro v1 h\n  obtain ⟨x, h1, h2⟩ := h\n  obtain ⟨y, h3, h4⟩ := t\n  rw [h1.unique h3] at h2\n"
         "  exact h2.symm.trans h4")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("least_crt_square", ("n",) * 4, LANE_TYPED, "ℕ",
          "the least natural x of a CRT class, squared: `IsLeast` pins the least member (the `least_crt_power` "
          "form), its witness decided and every other member bounded by `omega` (question words: the square of the "
          "least non-negative CRT solution, x≡r₁ (mod m₁), x≡r₂ (mod m₂)); refs: r₁, m₁, r₂, m₂")
def _least_crt_square(args, value):
    op = "least_crt_square"
    r1, m1, r2, m2 = signed_ints(op, args)
    x = _least_crt(op, r1, m1, r2, m2)
    return _least_crt_value(op, r1, m1, r2, m2, "x ^ 2", x * x, value)


@_lean_op("least_crt_multiple", ("n",) * 5, LANE_TYPED, "ℕ",
          "k times the least natural x of a CRT class, in the `least_crt_square` form (question words: the k times "
          "the least non-negative CRT solution, x≡r₁ (mod m₁), x≡r₂ (mod m₂), k=…); refs: r₁, m₁, r₂, m₂, k")
def _least_crt_multiple(args, value):
    op = "least_crt_multiple"
    r1, m1, r2, m2, k = signed_ints(op, args)
    if k < 0:
        raise LeanOpError("op_arg_type", f"{op}: k = {k} must be natural")
    x = _least_crt(op, r1, m1, r2, m2)
    return _least_crt_value(op, r1, m1, r2, m2, f"{k} * x", k * x, value)
