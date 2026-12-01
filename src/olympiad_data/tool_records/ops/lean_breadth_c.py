"""Lean ops of the verified-goal breadth siblings of bands 80-84 (Spec 03, W-VB80).

Bands 80 (measure and probability), 81 (metric and topological spaces), 82 (category language), 83 (applied
assembly) and 84 (algorithms and proof checks) have one generator per stage. The parents (80.1-80.8, 81.1-81.8,
82.1-82.8, 83.1-83.8, 84.1-84.10) ask for nothing (`traces/QUESTIONS-71-84.md`); the siblings (`generators/
verified_goal_siblings.py`, specs in `verified_goal_siblings_77_84.py`) ask. Their data is prose with no `$...$`
span: `mu: a=1, b=6. f: a=2, b=3.`, `d(0,1)=2`, `f={0↦0,1↦2,2↦1}`, `a=15 mod m=26`, so the ops read prose values
(`eN`: a value head `a=1/2`), question numbers (`nN`) and question maps (`dN`). Each op checks that its references
are an instance of the object it states (`op_arg_type`), computes the answer from the question and refuses a guess
that names another value (`value_disagrees`) or another outcome (`verdict_disagrees`), so a false statement never
reaches the kernel.

| op | stage | statement |
|---|---|---|
| `b80_atom_integral` | 80.10 | `MeasureTheory.integral μ ![f(a), f(b), …] = ?1`, μ = Σ μ(a)•δ_a over `Fin n`, written in place |
| `b81_metric_axioms` | 81.9 | d a binder `d = ![![…]]`; `metric`: symmetry, `d i j = 0 ↔ i = j` and the triangle inequality; `not_metric`: their negation |
| `b81_ball_card_open`, `b81_ball_card_closed` (and `_q`) | 81.16 | `(Finset.univ.filter fun j : Fin 3 => (![![…]] : Fin 3 → Fin 3 → ℚ) c j < r).card = ?1` (`≤ r` closed), d in place |
| `b83_int_square_min` | 83.12 | `IsLeast {v : ℤ | ∃ x : ℤ, lo ≤ x ∧ x ≤ hi ∧ v = x ^ 2} ?1` |
| `b84_perm_inverse_reversal` | 84.13 | f, g binders in `Equiv.Perm (Fin 3)` by cycle notation (the identity `1` in place); `g⁻¹ * f⁻¹ = (g * f)⁻¹` or `≠` |
| `b84_power_hit_square`, `_cube`, `_fourth` | 84.15 | `∃ r ∈ Finset.range m, r ^ e % m = t` or its negation |
| `b84_zmod_inverse` | 84.16 | `a * ?1 % m = 1 ∧ ?1 < m` over ℕ (the STYLE §5.6 residue form, the multiplier as the hole) |
| `b84_square_mod` | 84.17 | `n ^ 2 % 8 = ?1` (the STYLE §5.6 modular-power form) |

Conventions. The atoms the question names `a`, `b`, `c`, … (80.10) and the points `0`, `1`, `2`, … (81.9, 81.16) are
the elements `0`, `1`, `2`, … of `Fin n` in the question's order. A distance function the statement reads twice or
more is a binder with its defining equation (STYLE §5.2). The measure is used once, so it is written in place.
Scoped notation outside the STYLE §5.1 open table is not written: the integral is `MeasureTheory.integral μ f`, not
`∫ x, f x ∂μ` (`open MeasureTheory` is not in the table). A permutation is written in Mathlib's cycle notation
(`c[1, 2]`, `c[0, 1, 2]`, `1` for the identity), its cycles ordered from their least point; the kernel decides
equality of permutations of `Fin 3` (`decide +kernel`).

Reused, not redefined (STYLE §5.6, one op per concept): the shared checks `_disagree`, `_guess`, `_U_EQ`
(`lean_closure_a`), `check_decided`, `refuse_holes`, `signed_ints`, `prop_statement` (`lean_proof`), `_map_pairs`
(`lean_vgoal`) and `_fraction` (`lean_closure_read`). No op of another module states these concepts over the
questions of these stages: `power_residue_set` states a residue set over every n, `square_min_box` the real minimum
on [lo, hi] with 0 < lo, `mod_square` is `(a % m) ^ 2`, `inverse_or_collision` inverts a table.
"""
from __future__ import annotations

import itertools
from fractions import Fraction

from olympiad_data.tool_records.ops import transcribe as T
from olympiad_data.tool_records.ops.lean import (
    LANE_TYPED,
    NO_BINDERS,
    REL,
    LeanBuilt,
    LeanOpError,
    Term,
    _h,
    _Hole,
    _lean_op,
    _one,
    _statement,
)
from olympiad_data.tool_records.ops.lean_closure_a import _U_EQ, _disagree, _guess
from olympiad_data.tool_records.ops.lean_closure_read import _fraction
from olympiad_data.tool_records.ops.lean_proof import check_decided, prop_statement, refuse_holes, signed_ints
from olympiad_data.tool_records.ops.lean_vgoal import _map_pairs

# ---------------------------------------------------------------- shared reading


def _rat_text(x: Fraction) -> str:
    """A rational as a Lean term in operand position: `7`, `-7`, `7 / 2`, `-7 / 2`."""
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator} / {x.denominator}"


def _typed(x: Fraction, carrier: str) -> str:
    """A rational with its carrier: `(7 : ℝ)`, `(-7 / 2 : ℝ)`."""
    return f"({_rat_text(x)} : {carrier})"


def _value_of(op: str, atom) -> tuple:
    """(name, rational) of a prose value head `a=1/2` (`eN`)."""
    if not isinstance(atom, T.ProseSpan) or atom.head != "value" or not atom.name:
        raise LeanOpError("op_arg_type", f"{op}: {getattr(atom, 'ref', atom)!r} is not a prose value `name=v`")
    return atom.name, _fraction(atom)


def _ordered_pairs(k: int) -> list:
    """The pairs (i, j), i < j, of points 0..k−1 in the order the stages list them: (0,1), (0,2), …, (k−2,k−1)."""
    return [(i, j) for i in range(k) for j in range(i + 1, k)]


def _distance_table(op: str, nums: list, k: int) -> list:
    """The k × k table of a finite distance function from the triples `i, j, d(i,j)` the question writes for every
    pair i < j in order; the diagonal is 0 and the table is symmetric by construction (the question states each
    unordered pair once)."""
    pairs = _ordered_pairs(k)
    if len(nums) != 3 * len(pairs):
        raise LeanOpError("op_arg_type", f"{op}: {len(nums)} numbers for the {len(pairs)} pairs of {k} points")
    table = [[0] * k for _ in range(k)]
    for (i, j), (a, b, d) in zip(pairs, zip(*[iter(nums)] * 3)):
        if (a, b) != (i, j):
            raise LeanOpError("op_arg_type", f"{op}: the pair d({a},{b}) is not d({i},{j}) in the stage's order")
        if d < 0:
            raise LeanOpError("op_arg_type", f"{op}: d({a},{b}) = {d} is negative")
        table[i][j] = table[j][i] = d
    return table


def _matrix(rows: list) -> str:
    return "![" + ", ".join("![" + ", ".join(str(x) for x in r) + "]" for r in rows) + "]"


# ---------------------------------------------------------------- 80.10: the integral against point masses


@_lean_op("b80_atom_integral", ("e+",), LANE_TYPED, "ℝ",
          "the integral of f against a finite measure of point masses μ = Σ μ(a)·δ_a is Σ f(a)·μ(a): the integral "
          "splits over the sum of measures (`MeasureTheory.integral_add_measure`, every function on a finite type "
          "integrable), pulls out each mass (`integral_smul_nnreal_measure`) and is f(a) against δ_a "
          "(`integral_dirac`); the atoms are the "
          "points of `Fin n` in question order, μ is written in place as a sum of `NNReal` multiples of "
          "`MeasureTheory.Measure.dirac`, f as the vector of its values (question words: Find ∫f dμ=Σf(a)·μ(a)); "
          "refs: the masses `a=…` after `mu:`, then f's values `a=…` after `f:`, in one run")
def _b80_atom_integral(args, value):
    op = "b80_atom_integral"
    vals = [_value_of(op, a) for a in args]
    k = len(vals) // 2
    if k < 1 or len(vals) != 2 * k:
        raise LeanOpError("op_arg_type", f"{op}: {len(vals)} prose values, not a mass and a value per atom")
    mu, f = vals[:k], vals[k:]
    names = [n for n, _ in mu]
    if [n for n, _ in f] != names or len(set(names)) != k:
        raise LeanOpError("op_arg_type", f"{op}: the masses {names} and f's atoms {[n for n, _ in f]} differ")
    if any(m < 0 for _, m in mu):
        raise LeanOpError("op_arg_type", f"{op}: a negative mass {[m for _, m in mu]} is no measure")
    want = sum(m * v for (_, m), (_, v) in zip(mu, f))
    _disagree(op, [want], _guess(op, value, 1))
    measure = " + ".join(f"{_typed(m, 'NNReal')} • MeasureTheory.Measure.dirac {i}" for i, (_, m) in enumerate(mu))
    fvec = "![" + ", ".join([_typed(f[0][1], "ℝ")] + [_rat_text(v) for _, v in f[1:]]) + "]"
    lhs = f"MeasureTheory.integral ({measure} : MeasureTheory.Measure (Fin {k})) {fvec} = "
    st = _statement("value", "eq", NO_BINDERS, (lhs, _h(1)), _one(value), "ℝ")
    if not 2 <= k <= 4:
        raise LeanOpError("op_arg_type", f"{op}: {k} atoms; the stage draws 2 to 4")
    split = ", ".join(["MeasureTheory.integral_add_measure .of_finite .of_finite"] * (k - 1))
    proof = (f"rw [{split}]",
             "simp only [MeasureTheory.integral_smul_nnreal_measure, MeasureTheory.integral_dirac]",
             "norm_num [NNReal.smul_def, Matrix.cons_val_two, Matrix.cons_val_three, Matrix.tail_cons, Matrix.head_cons]")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 81.9: a metric on finitely many points

_METRIC, _NOT_METRIC = "metric", "not_metric"


def _metric_axioms(k: int) -> str:
    return (f"(∀ i j : Fin {k}, d i j = d j i) ∧ (∀ i j : Fin {k}, d i j = 0 ↔ i = j) ∧ "
            f"∀ i j l : Fin {k}, d i l ≤ d i j + d j l")


@_lean_op("b81_metric_axioms", ("n+",), LANE_TYPED, "",
          "a function d on finitely many points is a metric when it is symmetric, zero exactly on the diagonal and "
          "satisfies the triangle inequality; d is the table `Fin k → Fin k → ℕ` of the distances the question "
          "lists, a binder with its defining equation (it is read many times), and the kernel decides the three "
          "axioms (`decide +kernel`) (question words: decide whether d is a metric on these points; answer metric or "
          "not_metric); refs: the first point 0, then every triple i, j, d(i,j)", kind="verdict")
def _b81_metric_axioms(args, outcome, value):
    op = "b81_metric_axioms"
    refuse_holes(op, value)
    nums = signed_ints(op, args)
    if not nums or nums[0] != 0:
        raise LeanOpError("op_arg_type", f"{op}: the points start at {nums[:1]}, not at 0")
    rest = nums[1:]
    k = next((k for k in (3, 4) if 3 * len(_ordered_pairs(k)) == len(rest)), None)
    if k is None:
        raise LeanOpError("op_arg_type", f"{op}: {len(rest)} numbers are not the triples of 3 or 4 points")
    d = _distance_table(op, rest, k)
    ok = all(d[i][j] > 0 for i, j in _ordered_pairs(k)) and all(
        d[i][l] <= d[i][j] + d[j][l] for i, j, l in itertools.product(range(k), repeat=3))
    check_decided(op, outcome, _METRIC if ok else _NOT_METRIC, (_METRIC, _NOT_METRIC), f"d = {d}")
    binders = NO_BINDERS.data("d", f"Fin {k} → Fin {k} → ℕ").hyp(Term(f"d = {_matrix(d)}", REL))
    axioms = _metric_axioms(k)
    stmts = {_METRIC: prop_statement(axioms, binders), _NOT_METRIC: prop_statement(f"¬ ({axioms})", binders)}
    other = _NOT_METRIC if outcome == _METRIC else _METRIC
    return LeanBuilt(stmts[outcome], ("subst h1", "decide +kernel"), others=((other, stmts[other]),),
                     witness=("exact ⟨_, rfl⟩",))


# ---------------------------------------------------------------- 81.16: the size of a ball in a 3-point metric


def _register_ball(closed: bool, frac: bool) -> None:
    name = f"b81_ball_card_{'closed' if closed else 'open'}" + ("_q" if frac else "")
    rel = "≤" if closed else "<"
    radius = "the numerator and the denominator of r" if frac else "r"

    @_lean_op(name, ("n+",), LANE_TYPED, "ℕ",
              f"the {'closed' if closed else 'open'} ball of radius r centred at c in a finite metric space is the "
              f"set of points j with d(c, j) {rel} r, so |B| is the card of `Finset.univ.filter`; d is the table "
              "`Fin 3 → Fin 3 → ℚ` of the distances the question lists, written in place (it is read once), and "
              f"the kernel counts (`decide +kernel`) (question words: the {'closed' if closed else 'open'} ball of "
              f"radius r centered at c; find |B|); refs: the points 0, 1, 2, every triple i, j, d(i,j), {radius}, c")
    def build(args, value, _closed=closed, _frac=frac, _name=name, _rel=rel):
        nums = signed_ints(_name, args)
        tail = 3 if _frac else 2
        if nums[:3] != [0, 1, 2] or len(nums) != 3 + 9 + tail:
            raise LeanOpError("op_arg_type", f"{_name}: {nums} are not the points 0,1,2, three triples, r and c")
        d = _distance_table(_name, nums[3:12], 3)
        if any(d[i][j] <= 0 for i, j in _ordered_pairs(3)):
            raise LeanOpError("op_arg_type", f"{_name}: a distance of {d} is not positive")
        if _frac:
            p, q, c = nums[12:]
            if q <= 1 or p <= 0 or Fraction(p, q).denominator != q:
                raise LeanOpError("op_arg_type", f"{_name}: {p}/{q} is not a radius in lowest terms")
            r = Fraction(p, q)
        else:
            r, c = Fraction(nums[12]), nums[13]
            if r <= 0:
                raise LeanOpError("op_arg_type", f"{_name}: the radius {r} is not positive")
        if c not in (0, 1, 2):
            raise LeanOpError("op_arg_type", f"{_name}: the centre {c} is not a point 0, 1, 2")
        inside = sum((d[c][j] <= r) if _closed else (d[c][j] < r) for j in range(3))
        _disagree(_name, [Fraction(inside)], _guess(_name, value, 1))
        lhs = (f"(Finset.univ.filter fun j : Fin 3 => ({_matrix(d)} : Fin 3 → Fin 3 → ℚ) {c} j {_rel} "
               f"{_rat_text(r)}).card = ")
        st = _statement("value", "eq", NO_BINDERS, (lhs, _h(1)), _one(value), "ℕ")
        return LeanBuilt(st, ("decide +kernel",))


for _closed, _frac in itertools.product((False, True), repeat=2):
    _register_ball(_closed, _frac)


# ---------------------------------------------------------------- 83.12: the least square over an integer range


@_lean_op("b83_int_square_min", ("n", "n"), LANE_TYPED, "ℤ",
          "the least value of x² over the integers of [lo, hi] (STYLE §5.6: `IsLeast` of the set-builder of the values "
          "x² with lo ≤ x ≤ hi): it is 0 at x = 0 when the range holds 0, else the square of the end nearest 0, and "
          "every other square is at least it (`positivity`, or `nlinarith` from the range) (question words: integer "
          "range [lo,hi]; find the minimum of x² over x in this range); refs: lo, hi")
def _b83_int_square_min(args, value):
    op = "b83_int_square_min"
    lo, hi = signed_ints(op, args)
    if not lo <= hi:
        raise LeanOpError("op_arg_type", f"{op}: the range [{lo}, {hi}] is empty")
    x0 = 0 if lo <= 0 <= hi else (hi if hi < 0 else lo)
    _disagree(op, [Fraction(x0 * x0)], _guess(op, value, 1))
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{v : ℤ | ∃ x : ℤ, {lo} ≤ x ∧ x ≤ {hi} ∧ v = x ^ 2}} ", _Hole(1, True)), _one(value), "ℤ")
    if x0 == 0:
        bound = ("rintro v ⟨x, -, -, rfl⟩", "positivity")
    else:
        bound = ("rintro v ⟨x, h1, h2, rfl⟩", "nlinarith")
    proof = (f"refine ⟨⟨{x0}, by norm_num, by norm_num, by norm_num⟩, ?_⟩",) + bound
    return LeanBuilt(st, proof)


# ---------------------------------------------------------------- 84.13: the inverse of a composite of permutations

_HOLDS, _VIOLATED = "inverse_reversal_holds", "inverse_reversal_violated"


def _perm(op: str, atom) -> tuple:
    """The permutation of {0, 1, 2} a question map `{0↦a,1↦b,2↦c}` lists, as its image tuple."""
    pairs = _map_pairs(op, atom)
    if [k for k, _ in pairs] != [0, 1, 2] or sorted(v for _, v in pairs) != [0, 1, 2]:
        raise LeanOpError("op_arg_type", f"{op}: {atom.text!r} is not a permutation of {{0, 1, 2}} in key order")
    return tuple(v for _, v in pairs)


def _cycles(p: tuple) -> str:
    """Mathlib's cycle notation of a permutation: `1`, `c[1, 2]`, `c[0, 2, 1]`; each cycle from its least point."""
    seen, out = set(), []
    for s in range(len(p)):
        if s in seen or p[s] == s:
            seen.add(s)
            continue
        cyc, x = [], s
        while x not in seen:
            seen.add(x)
            cyc.append(x)
            x = p[x]
        out.append("c[" + ", ".join(str(v) for v in cyc) + "]")
    return " * ".join(out) if out else "1"


@_lean_op("b84_perm_inverse_reversal", ("d", "d"), LANE_TYPED, "",
          "the inverse of a composite reverses the order, (g ∘ f)⁻¹ = f⁻¹ ∘ g⁻¹; the declared candidate g⁻¹ ∘ f⁻¹ "
          "keeps the order, so it is the inverse exactly when f and g commute. f and g are `Equiv.Perm (Fin 3)` "
          "binders in cycle notation, `*` is composition (`(g * f) x = g (f x)`), and the kernel decides the "
          "equation (question words: f, g permutations, h=g∘f; decide whether the candidate g⁻¹∘f⁻¹ equals h⁻¹; "
          "answer inverse_reversal_holds or inverse_reversal_violated); refs: f, g", kind="verdict")
def _b84_perm_inverse_reversal(args, outcome, value):
    op = "b84_perm_inverse_reversal"
    refuse_holes(op, value)
    f, g = _perm(op, args[0]), _perm(op, args[1])
    inv = lambda p: tuple(p.index(x) for x in range(3))  # noqa: E731
    h = tuple(g[f[x]] for x in range(3))
    cand = tuple(inv(g)[inv(f)[x]] for x in range(3))
    check_decided(op, outcome, _HOLDS if cand == inv(h) else _VIOLATED, (_HOLDS, _VIOLATED), f"f = {f}, g = {g}")
    # A permutation other than the identity is read twice, so it is a binder with its defining equation; the
    # identity is the numeral 1, written in place at each use with its type (STYLE §4.3, L68).
    names = [n for n, p in (("f", f), ("g", g)) if _cycles(p) != "1"]
    binders = NO_BINDERS.data(" ".join(names), "Equiv.Perm (Fin 3)") if names else NO_BINDERS
    for n in names:
        binders = binders.hyp(Term(f"{n} = {_cycles(f if n == 'f' else g)}", REL))
    term = {n: n if n in names else "(1 : Equiv.Perm (Fin 3))" for n in ("f", "g")}
    claim = f"{term['g']}⁻¹ * {term['f']}⁻¹ {{}} ({term['g']} * {term['f']})⁻¹"
    stmts = {_HOLDS: prop_statement(claim.format("="), binders), _VIOLATED: prop_statement(claim.format("≠"), binders)}
    other = _VIOLATED if outcome == _HOLDS else _HOLDS
    hyps = " ".join(f"h{i}" for i in range(1, len(names) + 1))
    proof = ((f"subst {hyps}",) if names else ()) + ("decide +kernel",)
    witness = ("exact ⟨" + ", ".join(["_"] * len(names) + ["rfl"] * len(names)) + "⟩",) if names else None
    return LeanBuilt(stmts[outcome], proof, others=((other, stmts[other]),), witness=witness)


# ---------------------------------------------------------------- 84.15: is a target a power residue?

_ATTAINED, _NO_SOLUTION = "attained", "no_solution"


def _register_power_hit(word: str, e: int) -> None:
    name = f"b84_power_hit_{word}"

    @_lean_op(name, ("n", "n", "n"), LANE_TYPED, "",
              f"a target t is attained by f(r) = r^{e} mod m over the residues r = 0..m−1 exactly when some r in "
              f"`Finset.range m` has `r ^ {e} % m = t` (the STYLE §5.6 modular-power form, an existence verdict), "
              f"which the kernel decides (question words: f(r)=r to the {word}, taken mod m; decide whether target "
              "is attained by some f(r); answer attained or no_solution); refs: the first residue 0, m, t",
              kind="verdict")
    def build(args, outcome, value, _e=e, _name=name):
        refuse_holes(_name, value)
        r0, m, t = signed_ints(_name, args)
        if r0 != 0 or m < 2 or not 0 <= t < m:
            raise LeanOpError("op_arg_type", f"{_name}: r from {r0}, m = {m}, target {t} is not a residue question")
        hit = any(pow(r, _e, m) == t for r in range(m))
        check_decided(_name, outcome, _ATTAINED if hit else _NO_SOLUTION, (_ATTAINED, _NO_SOLUTION),
                      f"r^{_e} mod {m} = {t}")
        body = f"∃ r ∈ Finset.range {m}, r ^ {_e} % {m} = {t}"
        stmts = {_ATTAINED: prop_statement(body), _NO_SOLUTION: prop_statement(f"¬ {body}")}
        other = _NO_SOLUTION if outcome == _ATTAINED else _ATTAINED
        return LeanBuilt(stmts[outcome], ("decide +kernel",), others=((other, stmts[other]),))


for _word, _e in (("square", 2), ("cube", 3), ("fourth", 4)):
    _register_power_hit(_word, _e)


# ---------------------------------------------------------------- 84.16: the inverse of a modulo m


@_lean_op("b84_zmod_inverse", ("n", "n"), LANE_TYPED, "ℕ",
          "the inverse of a modulo m is the one residue inv < m with a·inv ≡ 1 (mod m); stated in the STYLE §5.6 "
          "residue form over ℕ, `a * inv % m = 1 ∧ inv < m`, decided by the kernel, and unique because a is a unit "
          "mod m (`omega` in `u`) (question words: find the modular inverse of a mod m, the unique inv with "
          "a·inv≡1 mod m); refs: a, m")
def _b84_zmod_inverse(args, value):
    op = "b84_zmod_inverse"
    a, m = signed_ints(op, args)
    if not (0 < a < m and m >= 2):
        raise LeanOpError("op_arg_type", f"{op}: a = {a}, m = {m} is not a residue 0 < a < m")
    try:
        inv = pow(a, -1, m)
    except ValueError:
        raise LeanOpError("op_arg_type", f"{op}: {a} has no inverse mod {m}") from None
    _disagree(op, [Fraction(inv)], _guess(op, value, 1))
    st = _statement("value", "eqs", NO_BINDERS, (f"{a} * ", _h(1), f" % {m} = 1 ∧ ", _h(1), f" < {m}"),
                    _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof="  intro v1 h\n  omega")


# ---------------------------------------------------------------- 84.17: a square modulo 8


@_lean_op("b84_square_mod", ("n", "n"), LANE_TYPED, "ℕ",
          "n² mod m is the residue `n ^ 2 % m` (the STYLE §5.6 modular-power form), decided by the kernel "
          "(question words: n=…; find n² mod m); refs: n, m")
def _b84_square_mod(args, value):
    op = "b84_square_mod"
    n, m = signed_ints(op, args)
    if n < 0 or m < 2:
        raise LeanOpError("op_arg_type", f"{op}: n = {n}, m = {m} is not a natural number and a modulus")
    _disagree(op, [Fraction(n * n % m)], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"{n} ^ 2 % {m} = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",))
